# Linux Log Analyzer API 🐧🔍

A high-performance FastAPI service powered by **DistilBERT** to classify Linux log severity and generate human-readable incident summaries.

## 🚀 Key Features
- **AI-Powered Diagnostics**: Uses a fine-tuned DistilBERT transformer (HuggingFace) to classify logs into `INFO`, `WARNING`, `ERROR`, and `CRITICAL`.
- **Intelligent Summarization**: Automatically generates plain-English incident reports for complex system logs.
- **Automated Operations**: 
  - **Log Rotation**: Scheduled Bash scripts move and archive old logs with timestamps.
  - **Batch Ingestion**: High-speed collection and analysis of log files via cron-scheduled scripts.
- **GCP Ready**:
  - **Cloud Run**: Fully containerized and ready for scalable deployment.
  - **Cloud Storage**: Automated artifact versioning for model checkpoints.

## 🛠️ Technology Stack
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Model**: [DistilBERT](https://huggingface.co/distilbert-base-uncased)
- **Environment**: Docker, GCP Cloud Run, GCP Cloud Storage
- **Scripts**: Bash/Shell, Python

## 📁 Project Structure
```text
├── api/
│   └── app.py            # FastAPI Application & Model Serving
├── scripts/
│   ├── rotate_logs.sh    # Log Rotation Script
│   ├── collect_logs.sh   # Batch Ingestion Implementation
│   └── crontab_example.txt # Scheduling Documentation
├── utils/
│   └── gcs.py            # GCP Cloud Storage Logic
├── train_model.py        # Model Fine-tuning & Versioning Logic
├── dockerfile            # Container Configuration
└── cloudbuild.yaml       # GCP CI/CD Pipeline
```

## ⚡ Deployment & Usage

### 1. Training & Versioning
Run the training script to fine-tune the model and (optionally) upload to GCS:
```bash
python train_model.py
```

### 2. Running Locally with Docker
```bash
docker build -t log-analyzer .
docker run -p 8080:8080 log-analyzer
```

### 3. Deploying to GCP Cloud Run
```bash
gcloud builds submit --config cloudbuild.yaml .
```

### 4. API Usage
**Endpoint**: `POST /predict`
```json
{
  "message": "Kernel panic detected"
}
```
**Response**:
```json
{
  "severity": "CRITICAL",
  "summary": "CRITICAL INCIDENT: Immediate investigation required. System reports: Kernel panic detected"
}
```

---
Built with ❤️ using FastAPI and HuggingFace.
