from fastapi import APIRouter, HTTPException
from bson import ObjectId
from app.database import get_db

router = APIRouter(prefix="/api/companies", tags=["companies"])


def serialize_company(doc: dict) -> dict:
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc


@router.get("/")
async def list_companies():
    db = get_db()
    cursor = db.companies.find({})
    companies = await cursor.to_list(length=100)
    return [serialize_company(c) for c in companies]


@router.get("/{company_id}")
async def get_company(company_id: str):
    db = get_db()
    company = await db.companies.find_one({"_id": ObjectId(company_id)})
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return serialize_company(company)
