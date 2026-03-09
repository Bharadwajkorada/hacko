import enum
from sqlalchemy import Column, Integer, String, Enum
from models.base import Base

class RoleEnum(str, enum.Enum):
    CITIZEN = "CITIZEN"
    POLICE = "POLICE"
    ADMIN = "ADMIN"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(Enum(RoleEnum), default=RoleEnum.CITIZEN)
    
    name = Column(String, index=True)
    father_name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    
    phone_number = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    aadhaar_number = Column(String, unique=True, index=True)
    
    password_hash = Column(String)
    
    # Specific fields for POLICE (can be null for citizens)
    station_assigned = Column(String, nullable=True)
    badge_number = Column(String, nullable=True, unique=True)
