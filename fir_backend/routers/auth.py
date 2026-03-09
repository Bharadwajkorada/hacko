from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database.db import get_db
from schemas.user import UserCreate, UserResponse, UserLogin, Token
from services.auth_service import AuthService
from routers.deps import get_current_user
from models.user import User

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    auth_service = AuthService(db)
    return auth_service.register_citizen(user_in)

@router.post("/login", response_model=Token)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    auth_service = AuthService(db)
    return auth_service.login(login_data)

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
