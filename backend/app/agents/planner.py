from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from app.core.llm_gateway import get_llm_model
from app.agents.state import AgentState
from app.tools.data_processing import get_dataset_info
from typing import List
import os

class Plan(BaseModel):
    steps: List[str] = Field(description="List of steps to analyze the data and answer the user query")
    suggestions: List[str] = Field(description="3 brief follow-up questions or analysis suggestions for the user based on the data")

def planner_node(state: AgentState):
    """
    Planner Agent: Analyzes the request and generates a step-by-step plan.
    """
    llm = get_llm_model(provider=state.get("provider"), agent_name="Planner")
    messages = state.get("messages", [])
    csv_file = state.get("csv_file_path", "No file provided")

    columns_info = "Unknown"
    if csv_file and os.path.exists(csv_file):
        try:
            info = get_dataset_info(csv_file)
            if "columns" in info:
                columns_info = ", ".join(info["columns"])
        except Exception as e:
            columns_info = f"Error reading columns: {str(e)}"


    system_prompt = """You are a Senior Data Analyst Planner.
    Your goal is to understand the user's request and the provided dataset structure.
    Create a concise, step-by-step plan for an Executor to analyze the data and produce the requested insights or visualizations.
    The Executor has access to the following HIGH-LEVEL TOOLS:
    - 'dataset_info': Get shape, columns, missing values.
    - 'column_stats': Get mean, max, min, distinct counts for a column.
    - 'group_by': Group by a column (or list of columns) and aggregate (sum, mean, max, min, count) another column.
    - 'plot': Generate bar, line, scatter, hist, or box plots. 

    It also has access to a 'python_code' fallback for complex custom logic.

    The data is available at the path provided in the context.

    Return a JSON object with:
    1. 'steps': list of instructions.
    2. 'suggestions': list of 3 distinct, interesting follow-up questions or analyses the user could ask next about this data.
    """

    previous_critique = state.get("critique")

    prompt_messages = [
        ("system", system_prompt),
        ("human", "User Request: {input}\nData File: {csv_file}\nDataset Columns: {columns}")
    ]

    if previous_critique:
        prompt_messages.append(("human", f"Previous Attempt Feedback (FIX THIS): {previous_critique}"))

    prompt = ChatPromptTemplate.from_messages(prompt_messages)

    chain = prompt | llm.with_structured_output(Plan, include_raw=True)

    last_message = messages[-1].content
    response = chain.invoke({"input": last_message, "csv_file": csv_file, "columns": columns_info})

    result = response["parsed"]
    raw_msg = response["raw"]

    usage_metadata = getattr(raw_msg, "usage_metadata", {}) or {}
    if not usage_metadata:
         usage_metadata = getattr(raw_msg, "response_metadata", {}).get("token_usage", {})
         if not usage_metadata:
             usage_metadata = getattr(raw_msg, "response_metadata", {}).get("usage", {})

    input_tokens = usage_metadata.get("input_tokens", usage_metadata.get("prompt_tokens", 0))
    output_tokens = usage_metadata.get("output_tokens", usage_metadata.get("completion_tokens", 0))

    if input_tokens == 0:
        input_tokens = len(last_message.split()) * 1.5 + 500
    if output_tokens == 0:
        output_tokens = len(str(result).split()) * 1.5

    current_usage = state.get("token_usage", {"input": 0, "output": 0})
    current_usage["input"] += input_tokens
    current_usage["output"] += output_tokens

    return {
        "plan": result.steps, 
        "suggestions": result.suggestions,
        "token_usage": current_usage
    }
