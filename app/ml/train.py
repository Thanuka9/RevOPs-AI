import joblib
import os
import datetime

def train_and_persist_model():
    """
    Simulates the training of the RCM prediction model and persists it for production use.
    In a real system, this would fit a scikit-learn model on CSV data.
    """
    model_path = "app/ml/rcm_model.joblib"
    
    # Simulate a "weights" model or a real scikit-learn one
    # For now, we save a dictionary that the loading logic can use
    model_data = {
        "version": "1.0.0",
        "trained_date": datetime.datetime.now().isoformat(),
        "weights": {
            "base_days": 15,
            "weight_billed_amount": 0.001,
            "weight_audit_status": 10
        }
    }
    
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model_data, model_path)
    print(f"Model successfully persisted at {model_path}")

if __name__ == "__main__":
    train_and_persist_model()
