from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
import torch
import os
import logging
from typing import List
from utils.gcs import download_model_from_gcs

# Configure Logging
log_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "app.log")
os.makedirs(os.path.dirname(log_path), exist_ok=True)
logging.basicConfig(
    filename=log_path,
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("linux-log-analyzer")

app = FastAPI(title="Linux Log Analyzer API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model and tokenizer
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "model")

try:
    # Optional GCS Sync
    BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")
    if BUCKET_NAME:
        logger.info(f"Syncing model from GCS bucket: {BUCKET_NAME}")
        download_model_from_gcs(BUCKET_NAME, "model", MODEL_PATH)

    tokenizer = DistilBertTokenizer.from_pretrained(MODEL_PATH)
    model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
    model.eval()
    logger.info("Model and tokenizer loaded successfully.")
except Exception as e:
    logger.error(f"Error loading model: {e}")
    tokenizer = None
    model = None

ID_TO_LABEL = {0: "INFO", 1: "WARNING", 2: "ERROR", 3: "CRITICAL"}

class LogEntry(BaseModel):
    message: str

class Prediction(BaseModel):
    severity: str
    summary: str

def generate_summary(message, severity):
    if severity == "INFO":
        return f"Normal activity detected: {message}"
    elif severity == "WARNING":
        return f"Warning alert: System behavior might be degraded. Context: {message}"
    elif severity == "ERROR":
        return f"Error detected: An operation failed to complete. Details: {message}"
    elif severity == "CRITICAL":
        return f"CRITICAL INCIDENT: Immediate investigation required. System reports: {message}"
    return "Unknown log state."

@app.post("/predict", response_model=Prediction)
async def predict(entry: LogEntry):
    if not model or not tokenizer:
        raise HTTPException(status_code=500, detail="Model not loaded")

    logger.info(f"Predicting for message: {entry.message[:50]}...")
    inputs = tokenizer(entry.message, return_tensors="pt", truncation=True, padding=True, max_length=64)
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        pred_id = torch.argmax(probs, dim=-1).item()
    
    severity = ID_TO_LABEL.get(pred_id, "UNKNOWN")
    summary = generate_summary(entry.message, severity)
    
    return Prediction(severity=severity, summary=summary)

@app.post("/predict-batch", response_model=List[Prediction])
async def predict_batch(entries: List[LogEntry]):
    if not model or not tokenizer:
        raise HTTPException(status_code=500, detail="Model not loaded")

    results = []
    logger.info(f"Batch prediction for {len(entries)} entries initiated.")
    
    for entry in entries:
        inputs = tokenizer(entry.message, return_tensors="pt", truncation=True, padding=True, max_length=64)
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
            pred_id = torch.argmax(probs, dim=-1).item()
        
        severity = ID_TO_LABEL.get(pred_id, "UNKNOWN")
        summary = generate_summary(entry.message, severity)
        results.append(Prediction(severity=severity, summary=summary))
        
    return results

@app.get("/health")
async def health():
    return {"status": "healthy", "model_loaded": (model is not None)}

# Serve Frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "frontend")
if os.path.exists(frontend_path):
    # Mounting at "/" allows index.html to find style.css and script.js naturally
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    import sys
    # Extract port from command line if --port is passed. Default to 7860 for HF Spaces.
    port = 7860
    if "--port" in sys.argv:
        try:
            port = int(sys.argv[sys.argv.index("--port") + 1])
        except (IndexError, ValueError):
            pass
    uvicorn.run(app, host="0.0.0.0", port=port)
