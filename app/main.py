from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, ingestion, predict, export
from app.db.database import Base, engine

# Create the database tables automatically on startup for MVP
try:
    Base.metadata.create_all(bind=engine)
except Exception:
    pass

app = FastAPI(title="RevOps AI", version="1.0.0", description="Predictive Revenue Operations and Data Auditing Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(ingestion.router, prefix="/api", tags=["ingestion"])
app.include_router(predict.router, prefix="/api", tags=["predict"])
app.include_router(export.router, prefix="/api", tags=["export"])

import logging
import time
from fastapi import Request

hipaa_logger = logging.getLogger("hipaa_audit")
hipaa_logger.setLevel(logging.INFO)
logger_file_handler = logging.FileHandler("hipaa_audit_log.txt")
hipaa_logger.addHandler(logger_file_handler)

@app.middleware("http")
async def audit_log_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    path = request.url.path
    if path.startswith("/api/export") or path.startswith("/api/ingest"):
        client_ip = request.client.host
        # Mask PHI: Body omitted, logging access only
        hipaa_logger.info(f"[HIPAA AUDIT] Route: {path} | IP: {client_ip} | Status: {response.status_code} | Time: {process_time:.4f}s | PHI_MASKED: <payload omitted>")
        
    return response

@app.get("/")
def read_root():
    return {"message": "Welcome to RevOps AI Platform API"}
