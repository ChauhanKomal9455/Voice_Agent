from fastapi import APIRouter, HTTPException, Query
from bson import ObjectId
from datetime import datetime
from app.database import get_db
from app.models import UpdateLeadStatusRequest

router = APIRouter(prefix="/api/customers", tags=["customers"])


def serialize_customer(doc: dict) -> dict:
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc


@router.get("/")
async def list_customers(company_id: str = Query(..., description="Filter by company ID")):
    db = get_db()
    cursor = db.customers.find({"company_id": company_id}).sort("created_at", 1)
    customers = await cursor.to_list(length=200)
    return [serialize_customer(c) for c in customers]


@router.get("/{customer_id}")
async def get_customer(customer_id: str):
    db = get_db()
    customer = await db.customers.find_one({"_id": ObjectId(customer_id)})
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return serialize_customer(customer)


@router.patch("/{customer_id}/status")
async def update_customer_status(customer_id: str, body: UpdateLeadStatusRequest):
    db = get_db()
    result = await db.customers.update_one(
        {"_id": ObjectId(customer_id)},
        {"$set": {"status": body.status, "updated_at": datetime.utcnow()}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Status updated", "status": body.status}


@router.post("/{customer_id}/reset")
async def reset_customer_status(customer_id: str):
    """Reset a customer back to PENDING for re-testing."""
    db = get_db()
    result = await db.customers.update_one(
        {"_id": ObjectId(customer_id)},
        {
            "$set": {
                "status": "PENDING",
                "vapi_call_id": None,
                "updated_at": datetime.utcnow(),
            }
        },
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer reset to PENDING"}
