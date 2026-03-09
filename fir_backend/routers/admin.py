from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database.db import get_db
from models.user import User
from schemas.user import PoliceCreate, UserResponse
from services.auth_service import AuthService
from routers.deps import get_current_active_admin

router = APIRouter()

@router.post("/create-police", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_police_account(
    police_in: PoliceCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_active_admin)
):
    service = AuthService(db)
    return service.register_police(current_admin, police_in)
