# Base image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app files
COPY . .

# Create required directories
RUN mkdir -p /data /cron

# Copy cron script and make it executable
COPY cron/cron.sh /cron/cron.sh
RUN chmod +x /cron/cron.sh

# Expose FastAPI port
EXPOSE 8080

# Start the FastAPI app using uvicorn
ENTRYPOINT ["uvicorn"]
CMD ["app.main:app", "--host", "0.0.0.0", "--port", "8080"]
