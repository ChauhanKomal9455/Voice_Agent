from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models import TriggerCampaignRequest
from app.agent.graph import dispatch_graph
from app.agent.state import AgentState

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


async def run_dispatch(company_id: str):
    """Run the dispatch graph in the background."""
    initial_state: AgentState = {
        "company_id": company_id,
        "pending_customers": None,
        "dispatched_calls": None,
        "vapi_call_id": None,
        "customer_id": None,
        "transcript": None,
        "summary": None,
        "evaluated_status": None,
        "evaluation_reasoning": None,
        "error": None,
    }
    result = await dispatch_graph.ainvoke(initial_state)
    return result


@router.post("/trigger")
async def trigger_campaign(body: TriggerCampaignRequest, background_tasks: BackgroundTasks):
    """Trigger outbound calls to all PENDING leads for a company."""
    if not body.company_id:
        raise HTTPException(status_code=400, detail="company_id is required")

    background_tasks.add_task(run_dispatch, body.company_id)

    return {
        "message": "Campaign triggered. Calls are being initiated in the background.",
        "company_id": body.company_id,
    }


@router.post("/trigger-sync")
async def trigger_campaign_sync(body: TriggerCampaignRequest):
    """Trigger outbound calls synchronously (for testing)."""
    if not body.company_id:
        raise HTTPException(status_code=400, detail="company_id is required")

    result = await run_dispatch(body.company_id)

    if result.get("error"):
        raise HTTPException(status_code=500, detail=result["error"])

    return {
        "message": "Campaign completed",
        "company_id": body.company_id,
        "dispatched_calls": result.get("dispatched_calls", []),
        "total_pending": len(result.get("pending_customers", [])),
    }
