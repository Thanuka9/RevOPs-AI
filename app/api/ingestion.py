import pandas as pd
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.data import RCMRecord
from app.services.auditor import run_audit_on_db
from app.services.monday import fetch_board_data

router = APIRouter()

@router.post("/ingest/csv")
async def ingest_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    
    try:
        df = pd.read_csv(file.file)
        
        # Expected columns: patient_id, service_date, billed_amount, paid_amount, status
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
    """
    Manually triggers the auditing script to find missing data.
    """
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
        
        # Trigger audit right after ingestion for Issue #3 integration
        audited = run_audit_on_db(db)
        
        return {
            "message": f"Successfully ingested {len(records_to_insert)} records from Monday.com.",
            "auditor_status": f"Audit automatically ran. Processed {audited} records."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error connecting to Monday.com API: {str(e)}")
