import enum
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from models.base import Base

class FIRStatusEnum(str, enum.Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    MORE_INFO_REQUIRED = "MORE_INFO_REQUIRED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class FIR(Base):
    __tablename__ = "firs"

    id = Column(String, primary_key=True, index=True) # UUID or generated ID
    citizen_id = Column(Integer, ForeignKey("users.id"))
    
    incident_type = Column(String)
    location = Column(String)
    incident_time = Column(DateTime)
    
    description = Column(Text) # Original user input
    generated_narrative = Column(Text) # LLM generated formal narrative
    
    suspect_details = Column(Text, nullable=True)
    witness_details = Column(Text, nullable=True)
    
    status = Column(Enum(FIRStatusEnum), default=FIRStatusEnum.DRAFT)
    
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    citizen = relationship("User", foreign_keys=[citizen_id])
    officer = relationship("User", foreign_keys=[assigned_officer_id])
    evidence_items = relationship("Evidence", back_populates="fir")
