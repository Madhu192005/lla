#!/bin/bash

# API Endpoint
API_URL="http://localhost:8000/predict"
LOG_FILE="./data/logs.csv"

if [ ! -f "$LOG_FILE" ]; then
    echo "Log file $LOG_FILE not found."
    exit 1
fi

echo "Processing logs from $LOG_FILE..."

# Read first 5 lines for testing purposes
tail -n +2 "$LOG_FILE" | head -n 5 | while IFS=',' read -r message severity
do
    echo "Analyzing: $message"
    curl -s -X POST "$API_URL" \
         -H "Content-Type: application/json" \
         -d "{\"message\": \"$message\"}" | python -m json.tool
done
