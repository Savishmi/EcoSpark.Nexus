from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    role: str = "staff"
class UserOut(BaseModel):
    id: int; name: str; email: EmailStr; role: str; active: bool
    model_config = ConfigDict(from_attributes=True)
class Login(BaseModel):
    email: EmailStr
    password: str
class EquipmentIn(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    asset_tag: str = Field(min_length=2, max_length=60)
    category: str
    status: str = "available"
    condition: str = "good"
    location: str = "Main office"
    priority: str = "normal"
    notes: str = ""
class EquipmentOut(EquipmentIn):
    id: int; assigned_to: int | None = None; due_date: date | None = None
    model_config = ConfigDict(from_attributes=True)
class AssignIn(BaseModel):
    user_id: int
    due_date: date | None = None
class ActivityOut(BaseModel):
    id: int; action: str; detail: str; created_at: datetime
    model_config = ConfigDict(from_attributes=True)
