import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.user import User, RoleEnum
from models.fir import FIR, FIRStatusEnum
from schemas.fir import FIRCreate, FIREdit, FIRStatusUpdate
from services.llm_service import llm_service

class FIRService:
    def __init__(self, db: Session):
        self.db = db

    def start_fir(self, citizen: User, fir_in: FIRCreate) -> FIR:
        fir_id = str(uuid.uuid4())
        
        # Pre-generate narrative using LLM synchronously
        # In a real system, you might do this async, but doing it here is fine for now
        narrative = llm_service.generate_fir_narrative(fir_in.model_dump())
        
        db_fir = FIR(
            id=fir_id,
            citizen_id=citizen.id,
            incident_type=fir_in.incident_type,
            location=fir_in.location,
            incident_time=fir_in.incident_time,
            description=fir_in.description,
            suspect_details=fir_in.suspect_details,
            witness_details=fir_in.witness_details,
            generated_narrative=narrative,
            status=FIRStatusEnum.DRAFT
        )
        
        self.db.add(db_fir)
        self.db.commit()
        self.db.refresh(db_fir)
        return db_fir

    def edit_draft(self, citizen: User, fir_id: str, edit_in: FIREdit) -> FIR:
        fir = self.db.query(FIR).filter(FIR.id == fir_id, FIR.citizen_id == citizen.id).first()
        if not fir:
            raise HTTPException(status_code=404, detail="FIR not found")
        if fir.status != FIRStatusEnum.DRAFT:
            raise HTTPException(status_code=400, detail="Only drafts can be edited")
            
        fir.generated_narrative = edit_in.generated_narrative
        fir.suspect_details = edit_in.suspect_details
        fir.witness_details = edit_in.witness_details
        
        self.db.commit()
        self.db.refresh(fir)
        return fir

    def submit_fir(self, citizen: User, fir_id: str) -> FIR:
        fir = self.db.query(FIR).filter(FIR.id == fir_id, FIR.citizen_id == citizen.id).first()
        if not fir:
            raise HTTPException(status_code=404, detail="FIR not found")
        if fir.status != FIRStatusEnum.DRAFT:
            raise HTTPException(status_code=400, detail="Only drafts can be submitted")
            
        fir.status = FIRStatusEnum.SUBMITTED
        self.db.commit()
        self.db.refresh(fir)
        return fir

    def get_fir(self, user: User, fir_id: str) -> FIR:
        fir = self.db.query(FIR).filter(FIR.id == fir_id).first()
        if not fir:
            raise HTTPException(status_code=404, detail="FIR not found")
            
        if user.role == RoleEnum.CITIZEN and fir.citizen_id != user.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this FIR")
            
        return fir

    def get_police_firs(self, officer: User):
        if officer.role != RoleEnum.POLICE:
            raise HTTPException(status_code=403, detail="Not authorized")
        return self.db.query(FIR).all() # Should ideally filter by station
        
    def get_citizen_firs(self, citizen: User):
        return self.db.query(FIR).filter(FIR.citizen_id == citizen.id).all()

    def update_fir_status(self, officer: User, fir_id: str, update_in: FIRStatusUpdate) -> FIR:
        if officer.role != RoleEnum.POLICE:
            raise HTTPException(status_code=403, detail="Not authorized")
            
        fir = self.db.query(FIR).filter(FIR.id == fir_id).first()
        if not fir:
            raise HTTPException(status_code=404, detail="FIR not found")
            
        fir.status = update_in.status
        fir.assigned_officer_id = officer.id
        
        self.db.commit()
        self.db.refresh(fir)
        return fir
