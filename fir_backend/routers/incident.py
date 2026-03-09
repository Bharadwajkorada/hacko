from fastapi import APIRouter, Depends
from schemas.fir import IncidentAnalysisRequest, IncidentAnalysisResponse
from services.incident_service import IncidentService
from routers.deps import get_current_user
from models.user import User

router = APIRouter()

@router.post("/analyze", response_model=IncidentAnalysisResponse)
def analyze_incident(request: IncidentAnalysisRequest, current_user: User = Depends(get_current_user)):
    service = IncidentService()
    return service.analyze(request)
