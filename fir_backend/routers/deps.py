from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from database.db import get_db
from core.config import settings
from models.user import User, RoleEnum

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_active_citizen(current_user: User = Depends(get_current_user)):
    if current_user.role != RoleEnum.CITIZEN:
        raise HTTPException(status_code=403, detail="Not enough permissions. Requires CITIZEN role.")
    return current_user

def get_current_active_police(current_user: User = Depends(get_current_user)):
    if current_user.role != RoleEnum.POLICE:
        raise HTTPException(status_code=403, detail="Not enough permissions. Requires POLICE role.")
    return current_user

def get_current_active_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != RoleEnum.ADMIN:
        raise HTTPException(status_code=403, detail="Not enough permissions. Requires ADMIN role.")
    return current_user
