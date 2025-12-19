from langchain_core.prompts import ChatPromptTemplate
from app.core.llm_gateway import get_llm_model
from app.agents.state import AgentState

def summary_node(state: AgentState):
    llm = get_llm_model(provider=state.get("provider"), agent_name="Summary")
    messages = state.get("messages", [])
    user_query = messages[-1].content if messages else "Analyze the data."
    plan = state.get("plan", [])
    code = state.get("python_code", "")
    result = state.get("execution_result", {})
    output = result.get("output", "")
    error = result.get("error", "")

    system_prompt = """You are a Senior Data Analyst.
    Your team has performed an analysis to answer the user's request.

    User Request: {query}

    Analysis Plan:
    {plan}

    Executed Python Code:
    {code}

    Execution Output:
    {output}

    Errors (if any):
    {error}

    Task:
    Provide a clear, concise, and professional final answer to the user based on the execution output. 
    Interpret the numbers, trends, or results found. 

    You must ouput a clear Markdown format with a clear hierarchy with differents headings types,title, subtitle an so on.

    **FORMATTING GUIDELINES:**
    - Use **Markdown** for all formatting.
    - Use **bold** for key metrics or insights.
    - Use `tables` (Markdown syntax) to present structured data if appropriate.
    - Use bullet points for lists.
    - Do NOT recite the code or the technical steps unless necessary. Focus on the insights.
    - If there was an error, explain what happened and what couldn't be computed.

    **IMAGES:**
    - The execution result might contain generated charts (images).
    - If the "Execution Output" or context indicates a chart was generated, you MUST insert it into your response using the placeholder `![Chart Description](chart_index_0)` for the first image, `![...](chart_index_1)` for the second, etc.
    - Place the image markdown exactly where it makes sense in the analysis (e.g., "As shown in the chart below: \n\n![Sales Trend](chart_index_0)").
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
    ])

    chain = prompt | llm

    plan_str = "\n".join([f"- {step}" for step in plan])

    response = chain.invoke({
        "query": user_query,
        "plan": plan_str,
        "code": code,
        "output": output,
        "error": error
    })

    usage_metadata = getattr(response, "usage_metadata", {}) or {}
    if not usage_metadata:
         usage_metadata = getattr(response, "response_metadata", {}).get("token_usage", {})
         if not usage_metadata: usage_metadata = getattr(response, "response_metadata", {}).get("usage", {})

    input_tokens = usage_metadata.get("input_tokens", usage_metadata.get("prompt_tokens", 0))
    output_tokens = usage_metadata.get("output_tokens", usage_metadata.get("completion_tokens", 0))

    current_usage = state.get("token_usage", {"input": 0, "output": 0})
    if input_tokens == 0: input_tokens = 500
    if output_tokens == 0: output_tokens = len(response.content.split()) * 1.5
    current_usage["input"] += input_tokens
    current_usage["output"] += output_tokens

    return {"final_answer": response.content, "token_usage": current_usage}

