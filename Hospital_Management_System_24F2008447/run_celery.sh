#!/bin/bash
# Start Celery Worker and Beat Scheduler
cd backend
source venv/bin/activate

echo "Starting Celery Worker..."
celery -A app.celery worker --loglevel=info &

echo "Starting Celery Beat (scheduler)..."
celery -A app.celery beat --loglevel=info &

echo "Celery worker and beat started!"
wait
