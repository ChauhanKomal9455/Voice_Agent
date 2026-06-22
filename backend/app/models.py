from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class LeadStatus(str, Enum):
    PENDING = "PENDING"
    CALL_INITIATED = "CALL_INITIATED"
    QUALIFIED = "QUALIFIED"
    NOT_INTERESTED = "NOT_INTERESTED"
    FAILED = "FAILED"
    NEEDS_REVIEW = "NEEDS_REVIEW"

class Company(BaseModel):
    id: Optional[str] = None
    name: str
    industry: str
    prompt_instructions: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Customer(BaseModel):
    id: Optional[str] = None
    company_id: str
    name: str
    phone_number: str
    status: LeadStatus = LeadStatus.PENDING
    vapi_call_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class CallLog(BaseModel):
    id: Optional[str] = None
    customer_id: str
    company_id: str
    vapi_call_id: str
    transcript: Optional[str] = None
    summary: Optional[str] = None
    evaluation: Optional[str] = None
    status: LeadStatus
    duration: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Request/Response models
class TriggerCampaignRequest(BaseModel):
    company_id: str

class UpdateLeadStatusRequest(BaseModel):
    status: LeadStatus
