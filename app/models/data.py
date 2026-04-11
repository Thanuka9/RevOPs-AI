from sqlalchemy import Column, Integer, String, Float, Date, JSON
from app.db.database import Base

class RCMRecord(Base):
    __tablename__ = "rcm_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String(50), index=True)
    service_date = Column(Date, nullable=True)
    billed_amount = Column(Float, nullable=True)
    paid_amount = Column(Float, nullable=True)
    status = Column(String(50), nullable=True)
    audit_notes = Column(JSON, nullable=True) # Stores flagged missing info

class AgentPod(Base):
    __tablename__ = "agent_pods"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    status = Column(String(500), default="Idle")
    health = Column(String(100), default="Optimal")
