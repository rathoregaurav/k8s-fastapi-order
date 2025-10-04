from sqlalchemy import Column, Integer, String, Float, Date
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel
from datetime import date
from typing import Optional

Base = declarative_base()

# SQLAlchemy Models for PostgreSQL
class ProductDB(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    price = Column(Float, nullable=False)
    expiry_date = Column(Date)

# Pydantic Models for API
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    expiry_date: date

class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    expiry_date: date
    
    class Config:
        from_attributes = True

# MongoDB Models for request/response logging
class ApiLog(BaseModel):
    timestamp: str
    method: str
    endpoint: str
    request_body: Optional[dict] = None
    response_body: Optional[dict] = None
    status_code: int