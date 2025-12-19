from typing import TypedDict, Annotated, List, Any
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    csv_file_path: str
    plan: List[str]
    python_code: str
    execution_result: Any
    critique: str
    approved: bool
    revision_count: int
    provider: str
    token_usage: dict
    suggestions: List[str]
    final_answer: str
