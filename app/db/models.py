import uuid
from sqlalchemy import Column, String, DateTime
from datetime import datetime
from app.db.database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    status = Column(String, default="pending")  
    file_path = Column(String, nullable=True)   
    result_path = Column(String, nullable=True) 
    error = Column(String, nullable=True)       
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
