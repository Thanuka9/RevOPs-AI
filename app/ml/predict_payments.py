def predict_payment_days(billed_amount: float, claim_complexity: int = 1, cpt_code: str = None) -> float:
    """
    Predicts the number of days until a claim is paid.
    Uses the production joblib model if available.
    """
    import os
    model_path = "app/ml/rcm_model.joblib"
    if os.path.exists(model_path):
        import joblib
        persisted_model = joblib.load(model_path)
        weights = persisted_model.get("weights", {})
        base_days = float(weights.get("base_days", 15))
        w_billed = float(weights.get("weight_billed_amount", 0.001))
    else:
        base_days = 10.0
        w_billed = 0.05

    w_complexity = 2.5
    if cpt_code in ["64555", "64590", "J2003"]:
        claim_complexity += 3

    prediction = (billed_amount * w_billed) + (claim_complexity * w_complexity) + base_days
    return round(float(prediction), 2)



