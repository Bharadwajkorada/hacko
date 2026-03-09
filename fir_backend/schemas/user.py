from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from models.user import RoleEnum

class UserBase(BaseModel):
    name: str = Field(..., min_length=2)
    father_name: str = Field(..., min_length=2)
    age: int = Field(..., ge=18, le=120)
    gender: str
    phone_number: str = Field(..., min_length=10, max_length=15)
    email: Optional[EmailStr] = None
    aadhaar_number: str = Field(..., min_length=12, max_length=12)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

class PoliceCreate(BaseModel):
    name: str
    phone_number: str
    email: EmailStr
    password: str
    station_assigned: str
    badge_number: str

class UserLogin(BaseModel):
    username: str # Can be email or phone
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(UserBase):
    id: int
    role: RoleEnum
    station_assigned: Optional[str] = None
    badge_number: Optional[str] = None

    class Config:
        from_attributes = True
