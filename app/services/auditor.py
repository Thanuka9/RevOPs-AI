from typing import List, Dict
from sqlalchemy.orm import Session
from app.models.data import RCMRecord

def audit_record(record_data: dict) -> List[str]:
    """
    Business logic to identify missing data in RCM records.
    Returns a list of missing field names.
    """
    missing = []
    required_fields = ["patient_id", "service_date", "billed_amount", "status"]
    for field in required_fields:
        if field not in record_data or record_data[field] is None:
            missing.append(field)
            
    # Neurostimulation HCPCS updates
    if record_data.get("hcpcs_code") == "J2001":
        missing.append("fatal_error: J2001_deprecated_replace_with_J2003")
        
    return missing

def run_audit_on_db(db: Session):
    """
    Scans recent records to audit missing fields.
    """
    records = db.query(RCMRecord).filter(RCMRecord.audit_notes == None).all()
    audited_count = 0
    for record in records:
        record_dict = {
            "patient_id": record.patient_id,
            "service_date": record.service_date,
            "billed_amount": record.billed_amount,
            "status": record.status
        }
        missing = audit_record(record_dict)
        if missing:
            record.audit_notes = {"missing_fields": missing, "status": "flagged"}
        else:
            record.audit_notes = {"status": "clean"}
        audited_count += 1
    
    db.commit()
    return audited_count
