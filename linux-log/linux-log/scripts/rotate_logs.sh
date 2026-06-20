#!/bin/bash

LOG_DIR="./data"
ARCHIVE_DIR="./data/archive"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

mkdir -p $ARCHIVE_DIR

if [ -f "$LOG_DIR/logs.csv" ]; then
    echo "Rotating logs.csv to $ARCHIVE_DIR/logs_$TIMESTAMP.csv"
    mv "$LOG_DIR/logs.csv" "$ARCHIVE_DIR/logs_$TIMESTAMP.csv"
    touch "$LOG_DIR/logs.csv"
fi

if [ -f "$LOG_DIR/app.log" ]; then
    echo "Rotating app.log to $ARCHIVE_DIR/app_$TIMESTAMP.log"
    mv "$LOG_DIR/app.log" "$ARCHIVE_DIR/app_$TIMESTAMP.log"
    touch "$LOG_DIR/app.log"
fi
