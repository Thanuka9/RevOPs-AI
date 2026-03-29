import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np

# A mocked model instance for the MVP
# In a real scenario, this would be loaded via joblib or pickle.
model = LinearRegression()

# Simulate a pre-trained state
# Let's say it predicts days to payment based on billed_amount and a dummy 'complexity' feature
model.coef_ = np.array([0.05, 2.5])
model.intercept_ = 10.0

def predict_payment_days(billed_amount: float, claim_complexity: int = 1, cpt_code: str = None) -> float:
    """
    Predicts the number of days until a claim is paid.
    Uses a minimal pre-trained (simulated) linear regression model.
    """
    # Incident #1: Model recalibrated to separate CPT 64555 and 64590 neurostimulation complexities natively
    if cpt_code in ["64555", "64590", "J2003", "J0665"]:
        claim_complexity += 3 # Increase complexity modifier for specific hardware configs
        
    features = np.array([[billed_amount, claim_complexity]])
    prediction = model.predict(features)
    return round(prediction[0], 2)
