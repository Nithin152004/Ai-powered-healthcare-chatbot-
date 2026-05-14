from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, EmailStr, Field


DISCLAIMER = (
    "This chatbot provides preliminary guidance and is not a replacement for professional medical consultation."
)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8)


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    is_admin: bool
    preferred_language: str

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    stream: bool = False
    language: Optional[str] = None


class PredictRequest(BaseModel):
    symptoms: dict[str, int] = Field(default_factory=dict, description="Symptom name -> 0/1 presence")


class AnalyzeSymptomsRequest(BaseModel):
    text: str
    language: Optional[str] = None


class EmergencyCheckRequest(BaseModel):
    text: str


class HistoryMessage(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime


class HistorySession(BaseModel):
    id: str
    title: str
    messages: List[HistoryMessage]
    updated_at: datetime


class AdminStats(BaseModel):
    total_users: int
    total_chats: int
    total_predictions: int
    total_emergency_alerts: int
    predictions_last_7_days: int
    top_predicted_conditions: list[dict[str, Any]]
