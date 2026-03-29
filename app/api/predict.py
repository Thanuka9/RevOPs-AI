from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.ml.predict_payments import predict_payment_days

router = APIRouter()

class PredictionRequest(BaseModel):
    billed_amount: float
    claim_complexity: int = 1

class PredictionResponse(BaseModel):
    predicted_days_to_payment: float
    message: str

@router.post("/predict", response_model=PredictionResponse)
def get_prediction(request: PredictionRequest):
    if request.billed_amount < 0:
        raise HTTPException(status_code=400, detail="Billed amount cannot be negative.")
        
    days = predict_payment_days(request.billed_amount, request.claim_complexity)
    
    return {
        "predicted_days_to_payment": days,
        "message": f"Estimated payment timeline is {days} days."
    }
