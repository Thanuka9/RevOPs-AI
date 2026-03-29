from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.data import RCMRecord
from app.ml.predict_payments import predict_payment_days

router = APIRouter()

@router.get("/export/powerbi")
def export_powerbi(db: Session = Depends(get_db)):
    """
    Q2 Feature: Export all RCM records formatted as a flat OData/JSON schema for Microsoft Power BI.
    Combines audited flags and predictive ML outputs natively.
    """
    records = db.query(RCMRecord).all()
    
    export_data = []
    for r in records:
        cpt_code = getattr(r, 'cpt_code', None)
        
        predicted_days = None
        if r.billed_amount is not None:
             predicted_days = predict_payment_days(billed_amount=r.billed_amount, claim_complexity=1, cpt_code=cpt_code)

        audit_status = "clean"
        missing_fields = []
        if r.audit_notes and isinstance(r.audit_notes, dict):
             audit_status = r.audit_notes.get("status", audit_status)
             missing_fields = r.audit_notes.get("missing_fields", missing_fields)

        export_data.append({
            "record_id": r.id,
            "patient_id": r.patient_id,
            "service_date": str(r.service_date) if r.service_date else None,
            "billed_amount": float(r.billed_amount) if r.billed_amount else None,
            "paid_amount": float(r.paid_amount) if r.paid_amount else None,
            "status": r.status,
            "cpt_code": cpt_code,
            "hcpcs_code": getattr(r, 'hcpcs_code', None),
            "audit_status": audit_status,
            "missing_fields": ", ".join(missing_fields) if missing_fields else "None",
            "predicted_payment_timeline_days": predicted_days,
            "projected_revenue": r.billed_amount if r.status != 'Denied' else 0
        })
        
    return {"data": export_data}
