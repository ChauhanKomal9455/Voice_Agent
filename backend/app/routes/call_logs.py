from fastapi import APIRouter, Query
from app.database import get_db

router = APIRouter(prefix="/api/call-logs", tags=["call-logs"])


def serialize_log(doc: dict) -> dict:
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc


@router.get("/")
async def list_call_logs(
    company_id: str = Query(None),
    customer_id: str = Query(None),
):
    db = get_db()
    query = {}
    if company_id:
        query["company_id"] = company_id
    if customer_id:
        query["customer_id"] = customer_id

    cursor = db.call_logs.find(query).sort("created_at", -1).limit(100)
    logs = await cursor.to_list(length=100)
    return [serialize_log(log) for log in logs]
