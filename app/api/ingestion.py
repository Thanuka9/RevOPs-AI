import os
import pandas as pd
from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.data import RCMRecord, AgentPod
from app.services.auditor import run_audit_on_db
from app.services.monday import fetch_board_data
from app.ml.predict_payments import predict_payment_days

router = APIRouter()

@router.get("/records", response_model=List[dict])
def get_records(db: Session = Depends(get_db)):
    records = db.query(RCMRecord).all()
    result = []
    for r in records:
        audit_status = "Pending"
        if r.audit_notes:
            audit_status = "Auto-Approved" if r.audit_notes.get("status") == "clean" else "Manual Review"
        
        predicted_days = predict_payment_days(billed_amount=r.billed_amount or 0)
        prediction_date = (datetime.now() + timedelta(days=predicted_days)).strftime("%Y-%m-%d")
            
        result.append({
            "id": r.id,
            "patient_id": r.patient_id,
            "billed_amount": r.billed_amount if r.billed_amount else 0,
            "predicted_payment_date": prediction_date,
            "audit_status": audit_status
        })
    return result

@router.post("/ingest/csv")
async def ingest_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    try:
        df = pd.read_csv(file.file)
        records_to_insert = []
        for _, row in df.iterrows():
            record = RCMRecord(
                patient_id=str(row.get("patient_id", "")),
                service_date=pd.to_datetime(row.get("service_date")).date() if pd.notnull(row.get("service_date")) else None,
                billed_amount=float(row.get("billed_amount")) if pd.notnull(row.get("billed_amount")) else None,
                paid_amount=float(row.get("paid_amount")) if pd.notnull(row.get("paid_amount")) else None,
                status=str(row.get("status", "")) if pd.notnull(row.get("status")) else None
            )
            records_to_insert.append(record)
        db.add_all(records_to_insert)
        db.commit()
        return {"message": f"Successfully ingested {len(records_to_insert)} records."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.post("/audit/run")
def trigger_audit(db: Session = Depends(get_db)):
    audited = run_audit_on_db(db)
    return {"message": f"Audit complete. Processed {audited} records."}

@router.post("/ingest/monday/{board_id}")
async def fetch_and_ingest_monday(board_id: str, db: Session = Depends(get_db)):
    try:
        raw_data = await fetch_board_data(board_id)
        records_to_insert = []
        for row in raw_data:
            record = RCMRecord(
                patient_id=str(row.get("patient_id", "")),
                service_date=pd.to_datetime(row.get("service_date")).date() if row.get("service_date") else None,
                billed_amount=float(row.get("billed_amount")) if row.get("billed_amount") else None,
                status=str(row.get("status", "")) if row.get("status") else None
            )
            records_to_insert.append(record)
        db.add_all(records_to_insert)
        db.commit()
        audited = run_audit_on_db(db)
        return {
            "message": f"Successfully ingested {len(records_to_insert)} records from Monday.com.",
            "auditor_status": f"Audit automatically ran. Processed {audited} records."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to ingest from Monday.com: {str(e)}")

@router.get("/founder/audit/logs")
def get_audit_logs():
    log_path = "hipaa_audit_log.txt"
    if not os.path.exists(log_path):
        return {"logs": []}
    with open(log_path, "r") as f:
        lines = f.readlines()
        return {"logs": lines[-50:]}

@router.get("/agent/pods")
def get_agent_pods(db: Session = Depends(get_db)):
    pods = db.query(AgentPod).all()
    if not pods:
        # Seed default pods if empty
        defaults = ['CEO_AND_PM_POD', 'ENGINEERING_POD', 'DATA_ML_POD', 'DEVOPS_QA_POD', 'MARKETING_SALES_POD']
        for name in defaults:
            db.add(AgentPod(name=name))
        db.commit()
        pods = db.query(AgentPod).all()
    return pods

@router.post("/founder/agent/directives")
async def send_directive(directive: dict, db: Session = Depends(get_db)):
    from app.models.data import AgentPod
    agent_name = directive.get("agent", "Global")
    msg = directive.get("message", "")
    
    pod = db.query(AgentPod).filter(AgentPod.name == agent_name).first()
    if not pod:
        pod = AgentPod(name=agent_name)
        db.add(pod)
    
    pod.status = f"Executing Directive: {msg[:100]}"
    pod.health = "Busy"
    db.commit()
    
    print(f"[FOUNDER DIRECTIVE to {agent_name}]: {msg}")
    return {"status": "Directive Received", "acknowledgment": f"Pod {agent_name} has acknowledged the Founder's command."}
