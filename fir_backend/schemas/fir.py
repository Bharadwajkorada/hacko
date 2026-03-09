from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models.fir import FIRStatusEnum

class IncidentAnalysisRequest(BaseModel):
    description: str

class IncidentAnalysisResponse(BaseModel):
    incident_type: str
    immediate_steps: List[str]
    safety_guidance: str
    requires_fir: bool

class FIRCreate(BaseModel):
    incident_type: str
    location: str
    incident_time: datetime
    description: str
    suspect_details: Optional[str] = None
    witness_details: Optional[str] = None

class FIREdit(BaseModel):
    generated_narrative: str
    suspect_details: Optional[str] = None
    witness_details: Optional[str] = None

class FIRResponse(BaseModel):
    id: str
    citizen_id: int
    incident_type: str
    location: str
    incident_time: datetime
    description: str
    generated_narrative: Optional[str] = None
    suspect_details: Optional[str] = None
    witness_details: Optional[str] = None
    status: FIRStatusEnum
    assigned_officer_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class FIRStatusUpdate(BaseModel):
    status: FIRStatusEnum
