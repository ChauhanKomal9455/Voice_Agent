from datetime import datetime
from bson import ObjectId

COMPANIES = [
    {
        "_id": ObjectId("665000000000000000000001"),
        "name": "SunCity Realty",
        "industry": "Real Estate - Sales",
        "prompt_instructions": (
            "You are a friendly real estate agent from SunCity Realty. "
            "Your goal is to qualify leads interested in BUYING a property. "
            "Ask if they are looking to buy a home, their budget range, and preferred location. "
            "Be concise, warm, and professional. Keep the call under 2 minutes."
        ),
        "created_at": datetime.now(),
    },
    {
        "_id": ObjectId("665000000000000000000002"),
        "name": "UrbanNest Rentals",
        "industry": "Real Estate - Rentals",
        "prompt_instructions": (
            "You are a leasing consultant from UrbanNest Rentals. "
            "Your goal is to qualify leads interested in RENTING an apartment. "
            "Ask about their move-in timeline, number of bedrooms needed, and monthly budget. "
            "Be friendly, professional, and keep the conversation brief."
        ),
        "created_at": datetime.now(),
    },
]

CUSTOMERS = [
    # SunCity Realty leads
    {
        "_id": ObjectId("665000000000000000000011"),
        "company_id": "665000000000000000000001",
        "name": "Alice Johnson",
        "phone_number": "+17403187851",
        "status": "PENDING",
        "vapi_call_id": None,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
    {
        "_id": ObjectId("665000000000000000000012"),
        "company_id": "665000000000000000000001",
        "name": "Bob Martinez",
        "phone_number": "+17403187851",
        "status": "PENDING",
        "vapi_call_id": None,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
    {
        "_id": ObjectId("665000000000000000000013"),
        "company_id": "665000000000000000000001",
        "name": "Carol White",
        "phone_number": "+17403187851",
        "status": "PENDING",
        "vapi_call_id": None,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
    # UrbanNest Rentals leads
    {
        "_id": ObjectId("665000000000000000000021"),
        "company_id": "665000000000000000000002",
        "name": "David Lee",
        "phone_number": "+17403187851",
        "status": "PENDING",
        "vapi_call_id": None,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
    {
        "_id": ObjectId("665000000000000000000022"),
        "company_id": "665000000000000000000002",
        "name": "Eva Chen",
        "phone_number": "+17403187851",
        "status": "PENDING",
        "vapi_call_id": None,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    },
]

async def seed_database(db):
    """Seed the database with mock companies and customers if empty."""
    companies_count = await db.companies.count_documents({})
    if companies_count == 0:
        await db.companies.insert_many(COMPANIES)
        print(f"Seeded {len(COMPANIES)} companies")

    customers_count = await db.customers.count_documents({})
    if customers_count == 0:
        await db.customers.insert_many(CUSTOMERS)
        print(f"Seeded {len(CUSTOMERS)} customers")

    print("Database seeding complete.")
