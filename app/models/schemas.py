from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class TenantCreate(BaseModel):
    name: str
    domain: Optional[str] = None
    website_url: Optional[str] = None


class TenantResponse(BaseModel):
    id: int
    name: str
    domain: Optional[str]
    website_url: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TenantConfigurationResponse(BaseModel):
    id: int
    tenant_id: int
    openai_assistant_id: Optional[str]
    pinecone_namespace: Optional[str]
    business_name: Optional[str]
    business_description: Optional[str]
    location: Optional[Dict[str, Any]]
    faq_data: Optional[Dict[str, Any]]
    custom_settings: Optional[Dict[str, Any]]

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    phone_number: str
    name: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    tenant_id: int
    phone_number: str
    name: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class TwilioWebhookRequest(BaseModel):
    MessageSid: str
    AccountSid: str
    From: str
    To: str
    Body: str
    NumMedia: str = "0"


class TwilioWebhookResponse(BaseModel):
    message: str


class ClassCreate(BaseModel):
    name: str
    description: Optional[str] = None
    schedule: Dict[str, Any]
    capacity: int
    is_active: bool = True


class ClassResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    description: Optional[str]
    schedule: Dict[str, Any]
    capacity: int
    current_enrollment: int
    is_active: bool

    class Config:
        from_attributes = True


class ClassRegistrationResponse(BaseModel):
    id: int
    class_id: int
    user_id: int
    registered_at: datetime
    status: str

    class Config:
        from_attributes = True


class BusinessOnboardingRequest(BaseModel):
    tenant_id: int
    website_url: str
    business_name: str
    business_description: Optional[str] = None

