from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from models.base import Base

class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    fir_id = Column(String, ForeignKey("firs.id"))
    
    file_url = Column(String)
    file_type = Column(String) # 'image', 'video', 'document'
    
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    fir = relationship("FIR", back_populates="evidence_items")
