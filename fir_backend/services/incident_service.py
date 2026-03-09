from schemas.fir import IncidentAnalysisRequest, IncidentAnalysisResponse
from services.llm_service import llm_service

class IncidentService:
    def analyze(self, request: IncidentAnalysisRequest) -> IncidentAnalysisResponse:
        result = llm_service.analyze_incident(request.description)
        return IncidentAnalysisResponse(
            incident_type=result.get("incident_type", "Unknown"),
            immediate_steps=result.get("immediate_steps", []),
            safety_guidance=result.get("safety_guidance", ""),
            requires_fir=result.get("requires_fir", False)
        )
