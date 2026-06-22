import httpx
from app.config import settings

VAPI_BASE_URL = "https://api.vapi.ai"

async def trigger_outbound_call(
    customer_name: str,
    customer_phone: str,
    company_name: str,
    company_prompt: str,
    customer_id: str,
    company_id: str,
) -> dict:
    """Trigger an outbound call via Vapi AI."""

    system_prompt = (
        f"{company_prompt}\n\n"
        f"You are calling {customer_name} on behalf of {company_name}. "
        f"Introduce yourself naturally and begin the qualification process."
    )

    payload = {
        "assistantId": settings.VAPI_ASSISTANT_ID,
        "assistantOverrides": {
            "model": {
                "provider": "openai",
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt}
                ],
            },
            "variableValues": {
                "customer_name": customer_name,
                "company_name": company_name,
            },
        },
        "phoneNumberId": settings.VAPI_PHONE_NUMBER_ID,
        "customer": {
            "number": customer_phone,
            "name": customer_name,
        },
        "metadata": {
            "customer_id": customer_id,
            "company_id": company_id,
        },
    }

    headers = {
        "Authorization": f"Bearer {settings.VAPI_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{VAPI_BASE_URL}/call",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()
        return response.json()


async def get_call_details(call_id: str) -> dict:
    """Fetch call details from Vapi."""
    headers = {
        "Authorization": f"Bearer {settings.VAPI_API_KEY}",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            f"{VAPI_BASE_URL}/call/{call_id}",
            headers=headers,
        )
        response.raise_for_status()
        return response.json()
