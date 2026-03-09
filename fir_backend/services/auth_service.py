from sqlalchemy.orm import Session
from models.user import User, RoleEnum
from schemas.user import UserCreate, PoliceCreate, UserLogin
from core.security import get_password_hash, verify_password, create_access_token
from fastapi import HTTPException, status
import re

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register_citizen(self, user_in: UserCreate) -> User:
        # Check if exists
        existing_phone = self.db.query(User).filter(User.phone_number == user_in.phone_number).first()
        if existing_phone:
            raise HTTPException(status_code=400, detail="Phone number already registered")
        
        if user_in.email:
            existing_email = self.db.query(User).filter(User.email == user_in.email).first()
            if existing_email:
                raise HTTPException(status_code=400, detail="Email already registered")
                
        existing_aadhaar = self.db.query(User).filter(User.aadhaar_number == user_in.aadhaar_number).first()
        if existing_aadhaar:
            raise HTTPException(status_code=400, detail="Aadhaar already registered")

        hashed_password = get_password_hash(user_in.password)
        
        new_user = User(
            role=RoleEnum.CITIZEN,
            name=user_in.name,
            father_name=user_in.father_name,
            age=user_in.age,
            gender=user_in.gender,
            phone_number=user_in.phone_number,
            email=user_in.email,
            aadhaar_number=user_in.aadhaar_number,
            password_hash=hashed_password
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user

    def authenticate_user(self, login_data: UserLogin):
        # Username can be email or phone
        is_email = re.match(r"[^@]+@[^@]+\.[^@]+", login_data.username)
        
        if is_email:
            user = self.db.query(User).filter(User.email == login_data.username).first()
        else:
            user = self.db.query(User).filter(User.phone_number == login_data.username).first()
            
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        if not verify_password(login_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        return user

    def login(self, login_data: UserLogin):
        user = self.authenticate_user(login_data)
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role}
        )
        return {"access_token": access_token, "token_type": "bearer"}

    def register_police(self, admin_user: User, police_in: PoliceCreate) -> User:
        if admin_user.role != RoleEnum.ADMIN:
            raise HTTPException(status_code=403, detail="Only admins can create police accounts")
            
        # Same existence checks ...
        existing = self.db.query(User).filter(
            (User.phone_number == police_in.phone_number) | 
            (User.email == police_in.email) |
            (User.badge_number == police_in.badge_number)
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Phone, email, or badge already registered")

        new_police = User(
            role=RoleEnum.POLICE,
            name=police_in.name,
            phone_number=police_in.phone_number,
            email=police_in.email,
            password_hash=get_password_hash(police_in.password),
            station_assigned=police_in.station_assigned,
            badge_number=police_in.badge_number
        )
        self.db.add(new_police)
        self.db.commit()
        self.db.refresh(new_police)
        return new_police
