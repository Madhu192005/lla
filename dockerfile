FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install
COPY linux-log/linux-log/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Set environment variables
ENV PYTHONPATH="${PYTHONPATH}:/app/linux-log/linux-log"

EXPOSE 8080

# Run the API from the correct nested path
CMD ["uvicorn", "linux-log.linux-log.api.app:app", "--host", "0.0.0.0", "--port", "8080"]