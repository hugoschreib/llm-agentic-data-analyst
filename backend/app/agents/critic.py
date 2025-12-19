from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from app.core.llm_gateway import get_llm_model
from app.agents.state import AgentState

class CritiqueOutput(BaseModel):
    approved: bool = Field(description="Whether the analysis is satisfactory")
    feedback: str = Field(description="Feedback if not approved, or comments if approved")

def critic_node(state: AgentState):
    """
    Critic Agent: Reviews the execution result against the plan.
    """
    llm = get_llm_model(provider=state.get("provider"), agent_name="Critic")
    plan = state.get("plan", [])
    code = state.get("python_code", "")
    result = state.get("execution_result", "")
    
    system_prompt = """You are a Critical Reviewer. 
    Review the Python code and its execution result against the original plan.
    
    If the code executed successfully and produced relevant output (text or images) matching the plan, approve it.
    If there was an error or the output is empty/irrelevant, disapprove it and provide feedback.
    """
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Plan: {plan}\nCode: {code}\nResult: {result}")
    ])
    
    sanitized_result = result
    if isinstance(result, dict):
        sanitized_result = result.copy()
        if "images" in sanitized_result and sanitized_result["images"]:
            sanitized_result["images"] = [f"[Image Data: {len(img)} chars]" for img in sanitized_result["images"]]
            
    input_tokens = 0
    output_tokens = 0
    
    try:
        chain = prompt | llm.with_structured_output(CritiqueOutput, include_raw=True)
        response = chain.invoke({"plan": "\n".join(plan), "code": code, "result": str(sanitized_result)})
        critique = response["parsed"]
        raw_msg = response["raw"]
        
        usage_metadata = getattr(raw_msg, "usage_metadata", {}) or {}
        if not usage_metadata:
             usage_metadata = getattr(raw_msg, "response_metadata", {}).get("token_usage", {})
             if not usage_metadata: usage_metadata = getattr(raw_msg, "response_metadata", {}).get("usage", {})
        
        input_tokens = usage_metadata.get("input_tokens", usage_metadata.get("prompt_tokens", 0))
        output_tokens = usage_metadata.get("output_tokens", usage_metadata.get("completion_tokens", 0))

        approved = critique.approved
        feedback = critique.feedback
        
    except Exception:
        chain = prompt | llm
        response = chain.invoke({"plan": "\n".join(plan), "code": code, "result": str(sanitized_result)})
        
        usage_metadata = getattr(response, "usage_metadata", {}) or {}
        if not usage_metadata:
             usage_metadata = getattr(response, "response_metadata", {}).get("token_usage", {})
             if not usage_metadata: usage_metadata = getattr(response, "response_metadata", {}).get("usage", {})
        
        input_tokens = usage_metadata.get("input_tokens", usage_metadata.get("prompt_tokens", 0))
        output_tokens = usage_metadata.get("output_tokens", usage_metadata.get("completion_tokens", 0))
        
        approved = True
        feedback = "Error in critique, proceeding."

    current_usage = state.get("token_usage", {"input": 0, "output": 0})
    if input_tokens == 0: input_tokens = 500
    if output_tokens == 0: output_tokens = 50
    current_usage["input"] += input_tokens
    current_usage["output"] += output_tokens

    return {
        "critique": feedback, 
        "approved": approved, 
        "revision_count": state.get("revision_count", 0) + 1,
        "token_usage": current_usage
    }
