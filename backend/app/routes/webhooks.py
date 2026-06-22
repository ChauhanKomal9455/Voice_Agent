import json
import logging
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks
from app.agent.graph import evaluation_graph
from app.agent.state import AgentState
from app.database import get_db
from bson import ObjectId
from datetime import datetime

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


async def process_call_end(payload: dict):
    """Process a call-end webhook through the LangGraph evaluation pipeline."""
    try:
        message = payload.get("message", {})
        call = message.get("call", {})

        vapi_call_id = call.get("id", "") or message.get("callId", "")
        metadata = call.get("metadata", {}) or {}
        customer_id = metadata.get("customer_id", "")
        company_id = metadata.get("company_id", "")

        transcript = message.get("transcript", "")
        summary = message.get("summary", "")

        artifact = message.get("artifact", {})
        if not transcript and artifact:
            transcript = artifact.get("transcript", "")
        if not summary and artifact:
            summary = artifact.get("summary", "")

        logger.info(f"Processing call end: call_id={vapi_call_id}, customer_id={customer_id}")

        if not customer_id:
            db = get_db()
            customer = await db.customers.find_one({"vapi_call_id": vapi_call_id})
            if customer:
                customer_id = str(customer["_id"])
                company_id = customer.get("company_id", "")

        if not customer_id:
            logger.warning(f"No customer_id found for call {vapi_call_id}")
            return

        initial_state: AgentState = {
            "company_id": company_id,
            "pending_customers": None,
            "dispatched_calls": None,
            "vapi_call_id": vapi_call_id,
            "customer_id": customer_id,
            "transcript": transcript,
            "summary": summary,
            "evaluated_status": None,
            "evaluation_reasoning": None,
            "error": None,
        }

        result = await evaluation_graph.ainvoke(initial_state)
        logger.info(
            f"Evaluation complete: customer={customer_id}, "
            f"status={result.get('evaluated_status')}"
        )

    except Exception as e:
        logger.error(f"Error processing call-end webhook: {e}", exc_info=True)


@router.post("/vapi")
async def vapi_webhook(request: Request, background_tasks: BackgroundTasks):
    """Receive webhook events from Vapi AI."""
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    message = body.get("message", {})
    event_type = message.get("type", "")

    logger.info(f"Vapi webhook received: type={event_type}")

    if event_type in ("end-of-call-report", "call-ended", "end_of_call_report"):
        background_tasks.add_task(process_call_end, body)
        return {"status": "processing"}

    if event_type == "status-update":
        call = message.get("call", {})
        status = message.get("status", "")
        vapi_call_id = call.get("id", "")

        if status == "ended" and vapi_call_id:
            background_tasks.add_task(process_call_end, body)

        return {"status": "acknowledged"}

    return {"status": "ignored", "type": event_type}


@router.get("/health")
async def webhook_health():
    return {"status": "ok", "endpoint": "/api/webhooks/vapi"}
