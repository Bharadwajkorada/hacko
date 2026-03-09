from fastapi import APIRouter, Depends, status
from typing import List
from sqlalchemy.orm import Session
from database.db import get_db
from models.user import User
from schemas.fir import FIRCreate, FIREdit, FIRResponse
from services.fir_service import FIRService
from routers.deps import get_current_user, get_current_active_citizen

router = APIRouter()

@router.post("/start", response_model=FIRResponse, status_code=status.HTTP_201_CREATED)
def start_fir_draft(
    fir_in: FIRCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_active_citizen)
):
    service = FIRService(db)
    return service.start_fir(current_user, fir_in)

@router.put("/{fir_id}/edit", response_model=FIRResponse)
def edit_fir_draft(
    fir_id: str, 
    edit_in: FIREdit, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_active_citizen)
):
    service = FIRService(db)
    return service.edit_draft(current_user, fir_id, edit_in)

@router.post("/{fir_id}/submit", response_model=FIRResponse)
def submit_fir(
    fir_id: str, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_active_citizen)
):
    service = FIRService(db)
    return service.submit_fir(current_user, fir_id)

@router.get("/my-firs", response_model=List[FIRResponse])
def get_my_firs(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_active_citizen)
):
    service = FIRService(db)
    return service.get_citizen_firs(current_user)

@router.get("/{fir_id}", response_model=FIRResponse)
def get_fir(
    fir_id: str, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    service = FIRService(db)
    return service.get_fir(current_user, fir_id)
