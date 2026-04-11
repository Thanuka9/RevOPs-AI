from fastapi.testclient import TestClient
from app.main import app
import mimetypes

client = TestClient(app)

print("\n--- RevOps AI QA Assessment ---")

# 1. Root HTML Test
print("Testing Root / ...", end=" ")
r = client.get("/")
if r.status_code == 200 and "<div id=\"root\">" in r.text:
    print("SUCCESS")
else:
    print(f"FAILED (Status: {r.status_code}, Length: {len(r.text)})")
    if r.status_code != 200:
        print(f"Content: {r.text[:200]}")

# 2. Auth Endpoint Test
print("Testing Register ...", end=" ")
r = client.post("/auth/register", json={"email": "qa@test.ai", "password": "pass"})
if r.status_code == 200:
    print("SUCCESS")
else:
    print(f"FAILED ({r.status_code}) - {r.text}")

# 3. Predict Endpoint Test
print("Testing ML Predict ...", end=" ")
r = client.post("/api/predict", json={"billed_amount": 500, "service_date": "2026-03-29"})
if r.status_code == 200:
    print("SUCCESS")
else:
    print(f"FAILED ({r.status_code}) - {r.text}")

# 4. Stress Test Simulator
print("\n--- Simulation Stress Test ---")
import time
start = time.time()
for i in range(20):
    client.post("/api/predict", json={"billed_amount": 100, "service_date": "2026-03-29"})
elapsed = time.time() - start
print(f"20 Serial Predict Actions: {elapsed:.2f}s (Average: {elapsed/20:.2f}s)")

print("\n--- QA END ---")
