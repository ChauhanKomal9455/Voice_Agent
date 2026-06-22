from datetime import datetime
from bson import ObjectId
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage
from app.config import settings
from app.database import get_db
from app.vapi_client import trigger_outbound_call
from app.agent.state import AgentState

llm = ChatMistralAI(
    model="mistral-large-latest",
    api_key=settings.MISTRAL_API_KEY,
    temperature=0,
)

EVALUATION_SYSTEM_PROMPT = """You are an expert lead qualification analyst.
Analyze the provided call transcript and determine the lead's outcome.

Respond with ONLY a JSON object in this exact format:
{
  "status": "<one of: QUALIFIED, NOT_INTERESTED, FAILED, NEEDS_REVIEW>",
  "reasoning": "<brief explanation>"
}

Status definitions:
- QUALIFIED: The lead expressed genuine interest and provided useful qualification info
- NOT_INTERESTED: The lead clearly declined or showed no interest
- FAILED: The call failed technically (no answer, voicemail, disconnected early)
- NEEDS_REVIEW: Ambiguous outcome — human review needed
"""


async def dispatch_node(state: AgentState) -> AgentState:
    """Fetch PENDING customers and trigger Vapi outbound calls."""
    db = get_db()
    company_id = state["company_id"]

    try:
        company = await db.companies.find_one({"_id": ObjectId(company_id)})
        if not company:
            return {**state, "error": f"Company {company_id} not found"}

        cursor = db.customers.find({"company_id": company_id, "status": "PENDING"})
        customers = await cursor.to_list(length=100)

        if not customers:
            return {**state, "pending_customers": [], "dispatched_calls": []}

        dispatched = []
        for customer in customers:
            cid = str(customer["_id"])
            try:
                call_response = await trigger_outbound_call(
                    customer_name=customer["name"],
                    customer_phone=customer["phone_number"],
                    company_name=company["name"],
                    company_prompt=company["prompt_instructions"],
                    customer_id=cid,
                    company_id=company_id,
                )
                vapi_call_id = call_response.get("id", "")

                await db.customers.update_one(
                    {"_id": customer["_id"]},
                    {
                        "$set": {
                            "status": "CALL_INITIATED",
                            "vapi_call_id": vapi_call_id,
                            "updated_at": datetime.utcnow(),
                        }
                    },
                )
                dispatched.append({"customer_id": cid, "vapi_call_id": vapi_call_id})
            except Exception as e:
                await db.customers.update_one(
                    {"_id": customer["_id"]},
                    {"$set": {"status": "FAILED", "updated_at": datetime.utcnow()}},
                )
                dispatched.append({"customer_id": cid, "error": str(e)})

        return {
            **state,
            "pending_customers": [str(c["_id"]) for c in customers],
            "dispatched_calls": dispatched,
        }

    except Exception as e:
        return {**state, "error": str(e)}


async def evaluation_node(state: AgentState) -> AgentState:
    """Use Mistral LLM to evaluate the call transcript."""
    transcript = state.get("transcript", "")
    summary = state.get("summary", "")

    content = transcript or summary
    if not content:
        return {
            **state,
            "evaluated_status": "NEEDS_REVIEW",
            "evaluation_reasoning": "No transcript or summary available for evaluation.",
        }

    try:
        messages = [
            SystemMessage(content=EVALUATION_SYSTEM_PROMPT),
            HumanMessage(content=f"Call transcript/summary:\n\n{content}"),
        ]
        response = await llm.ainvoke(messages)
        raw = response.content.strip()

        import json
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        result = json.loads(raw)
        status = result.get("status", "NEEDS_REVIEW")
        reasoning = result.get("reasoning", "")

        valid_statuses = ["QUALIFIED", "NOT_INTERESTED", "FAILED", "NEEDS_REVIEW"]
        if status not in valid_statuses:
            status = "NEEDS_REVIEW"

        return {**state, "evaluated_status": status, "evaluation_reasoning": reasoning}

    except Exception as e:
        return {
            **state,
            "evaluated_status": "NEEDS_REVIEW",
            "evaluation_reasoning": f"Evaluation error: {str(e)}",
        }


async def state_update_node(state: AgentState) -> AgentState:
    """Update customer status in DB and store call log."""
    db = get_db()
    customer_id = state.get("customer_id")
    evaluated_status = state.get("evaluated_status", "NEEDS_REVIEW")
    vapi_call_id = state.get("vapi_call_id", "")

    if not customer_id:
        return {**state, "error": "No customer_id for state update"}

    try:
        await db.customers.update_one(
            {"_id": ObjectId(customer_id)},
            {
                "$set": {
                    "status": evaluated_status,
                    "updated_at": datetime.utcnow(),
                }
            },
        )

        await db.call_logs.insert_one(
            {
                "customer_id": customer_id,
                "company_id": state.get("company_id", ""),
                "vapi_call_id": vapi_call_id,
                "transcript": state.get("transcript"),
                "summary": state.get("summary"),
                "evaluation": state.get("evaluation_reasoning"),
                "status": evaluated_status,
                "created_at": datetime.utcnow(),
            }
        )

        return {**state}

    except Exception as e:
        return {**state, "error": str(e)}
