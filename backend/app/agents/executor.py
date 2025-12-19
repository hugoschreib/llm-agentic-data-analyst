from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from app.core.llm_gateway import get_llm_model
from app.agents.state import AgentState
from app.tools.python_sandbox import execute_python_code

class CodeOutput(BaseModel):
    code: str = Field(description="Executable Python code using provided tools")
    explanation: str = Field(description="Brief explanation of what the code does")

def executor_node(state: AgentState):

    llm = get_llm_model(provider=state.get("provider"), agent_name="Executor")
    plan = state["plan"]
    csv_file = state.get("csv_file_path", "")
    
    system_prompt = """You are a Data Analyst Executor.
    Your task is to write a Python script to execute the **entire** plan provided.
    
    You have access to the following pre-defined tools (functions) in your environment:
    
    1. `get_dataset_info(file_path)`: Returns metadata.
    2. `get_column_stats(file_path, column)`: Returns stats for a column.
        3. `perform_group_by(file_path, group_col, agg_col, operation='sum')`: 
           - `group_col` can be a string or list of strings.
           - Returns a dictionary result.
        
        The variable `file_path` is already defined in your environment. Use it.
        
        Write a script that:
        1. Executing the steps in the plan.
        2. Uses the tools `perform_group_by`, `get_dataset_info` etc. where appropriate to get data.
        3. **PRINTS** the results of these tool calls using `print()`.
            4. **FOR CHARTS**: Use `seaborn` (as `sns`) and `matplotlib.pyplot` (as `plt`).
               - **PREFER SEABORN**: Use `sns.barplot`, `sns.lineplot`, `sns.histplot`, etc.
               - **STYLE**: Set the style to look professional, e.g., `sns.set_theme(style='darkgrid')`.
               - `plt.figure(...)` to set size.
               - `plt.title(...)` to add title.
               - **DO NOT** call `plt.show()` or `plt.savefig()`. The system automatically captures the active figure.
            
            Example Script:
            ```python
            info = get_dataset_info(file_path)
            print("Dataset Info:", info)
            
            # Chart
            import pandas as pd
            import seaborn as sns
            import matplotlib.pyplot as plt
            
            df = pd.read_csv(file_path)
            
            plt.figure(figsize=(10, 6))
            sns.set_theme(style="darkgrid")
            sns.barplot(data=df, x='Region', y='Sales', estimator=sum)
            plt.title('Total Sales by Region')
            ```        """    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Plan: {plan}\nFile Path: {file_path}")
    ])
    
    def clean_code(code_str: str) -> str:
        return code_str.replace("```python", "").replace("```", "").strip()

    try:
        chain = prompt | llm.with_structured_output(CodeOutput, include_raw=True)
        response = chain.invoke({"plan": "\n".join(plan), "file_path": csv_file})
        result = response["parsed"]
        raw_msg = response["raw"]
        code = clean_code(result.code)
        explanation = result.explanation
        
        usage_metadata = getattr(raw_msg, "usage_metadata", {}) or {}
        if not usage_metadata:
             usage_metadata = getattr(raw_msg, "response_metadata", {}).get("token_usage", {})
             if not usage_metadata: usage_metadata = getattr(raw_msg, "response_metadata", {}).get("usage", {})
        
        input_tokens = usage_metadata.get("input_tokens", usage_metadata.get("prompt_tokens", 0))
        output_tokens = usage_metadata.get("output_tokens", usage_metadata.get("completion_tokens", 0))
        
    except Exception as e:
        print(f"Executor Structured Output Failed: {e}")
        chain = prompt | llm
        result = chain.invoke({"plan": "\n".join(plan), "file_path": csv_file})
        content = result.content
        if "```python" in content:
            code = content.split("```python")[1].split("```")[0].strip()
        else:
            code = content
        explanation = "Fallback execution"
        
        usage_metadata = getattr(result, "usage_metadata", {}) or {}
        if not usage_metadata:
             usage_metadata = getattr(result, "response_metadata", {}).get("token_usage", {})
             if not usage_metadata: usage_metadata = getattr(result, "response_metadata", {}).get("usage", {})
        
        input_tokens = usage_metadata.get("input_tokens", usage_metadata.get("prompt_tokens", 0))
        output_tokens = usage_metadata.get("output_tokens", usage_metadata.get("completion_tokens", 0))

    current_usage = state.get("token_usage", {"input": 0, "output": 0})
    if input_tokens == 0: input_tokens = 500
    if output_tokens == 0: output_tokens = len(code.split()) * 1.5
    
    current_usage["input"] += input_tokens
    current_usage["output"] += output_tokens

    execution_result = execute_python_code(code, csv_file)
    
    return {
        "python_code": code, 
        "execution_result": execution_result,
        "explanation": explanation,
        "token_usage": current_usage
    }
