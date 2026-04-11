import mimetypes
mimetypes.init()
mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('application/javascript', '.mjs')
mimetypes.add_type('text/css', '.css')

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import os
import logging
import time

from app.api import auth, ingestion, predict, export
from app.db.database import Base, engine, get_db
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException

# Create the database tables
try:
    Base.metadata.create_all(bind=engine)
except Exception:
    pass

app = FastAPI(title="RevOps AI Strategic Suites", version="1.0.1-FOUNDER")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# HIPAA Middleware
hipaa_logger = logging.getLogger("hipaa_audit")
hipaa_logger.setLevel(logging.INFO)
if not hipaa_logger.handlers:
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
        hipaa_logger.info(f"[HIPAA AUDIT] Route: {path} | IP: {client_ip} | Status: {response.status_code} | Time: {process_time:.4f}s")
    return response

# API Routes
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(ingestion.router, prefix="/api", tags=["ingestion"])
app.include_router(predict.router, prefix="/api", tags=["predict"])
app.include_router(export.router, prefix="/api", tags=["export"])

# Direct Strategic Routes for Founder's Suite (Certified)
@app.get("/api/founder/audit/logs")
def get_audit_logs():
    log_path = "hipaa_audit_log.txt"
    if not os.path.exists(log_path):
        return {"logs": []}
    with open(log_path, "r") as f:
        lines = f.readlines()
        return {"logs": lines[-50:]}

@app.post("/api/founder/agent/directives")
async def send_directive(request: Request):
    try:
        directive = await request.json()
        agent = directive.get("agent", "Global")
        msg = directive.get("message", "")
        # Real-time founder communication log
        print(f"[STRATEGIC DIRECTIVE to {agent}]: {msg}")
        return {"status": "Directive Received", "acknowledgment": f"Pod {agent} has acknowledged the Founder's command."}
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid directive format")


# SPA Routing: Exception handler for 404 to serve index.html
@app.exception_handler(404)
async def spa_handler(request: Request, exc):
    if not request.url.path.startswith("/api") and not request.url.path.startswith("/auth"):
         if os.path.exists("frontend/dist/index.html"):
            return FileResponse("frontend/dist/index.html")
    return JSONResponse(status_code=404, content={"message": "Not Found"})

# Static Files - MUST BE LAST
if os.path.exists("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")
