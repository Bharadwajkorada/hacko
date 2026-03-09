from fastapi import APIRouter, Depends
from typing import List
from sqlalchemy.orm import Session
from database.db import get_db
from models.user import User
from schemas.fir import FIRResponse, FIRStatusUpdate
from services.fir_service import FIRService
from routers.deps import get_current_active_police

router = APIRouter()

@router.get("/firs", response_model=List[FIRResponse])
def get_all_firs(
    db: Session = Depends(get_db), 
    current_police: User = Depends(get_current_active_police)
):
    service = FIRService(db)
    return service.get_police_firs(current_police)

@router.put("/firs/{fir_id}/status", response_model=FIRResponse)
def update_fir_status(
    fir_id: str, 
    update_in: FIRStatusUpdate, 
    db: Session = Depends(get_db), 
    current_police: User = Depends(get_current_active_police)
):
    service = FIRService(db)
    return service.update_fir_status(current_police, fir_id, update_in)
