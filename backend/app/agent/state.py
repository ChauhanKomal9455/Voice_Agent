from typing import Optional, List
from typing_extensions import TypedDict

class AgentState(TypedDict):
    # Dispatch inputs
    company_id: Optional[str]
    pending_customers: Optional[List[dict]]
    dispatched_calls: Optional[List[dict]]

    # Evaluation inputs
    vapi_call_id: Optional[str]
    customer_id: Optional[str]
    transcript: Optional[str]
    summary: Optional[str]

    # Evaluation output
    evaluated_status: Optional[str]
    evaluation_reasoning: Optional[str]

    # Errors
    error: Optional[str]
