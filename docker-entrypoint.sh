#!/bin/sh

# Docker entrypoint script for NLP Query Engine

set -e

echo "Starting NLP Query Engine..."

# Wait for database to be ready
if [ "$DATABASE_URL" ]; then
    echo "Waiting for database to be ready..."
    python3 -c "
import time
import psycopg2
import sys
from urllib.parse import urlparse

url = urlparse('$DATABASE_URL')
for i in range(30):
    try:
        conn = psycopg2.connect(
            host=url.hostname,
            port=url.port,
            user=url.username,
            password=url.password,
            database=url.path[1:]
        )
        conn.close()
        print('Database is ready!')
        break
    except Exception as e:
        print(f'Waiting for database... ({i+1}/30)')
        time.sleep(2)
else:
    print('No database connection string provided')
    sys.exit(1)
"
fi

# Initialize application data
echo "Initializing application data..."
mkdir -p /app/data /app/temp /app/logs

# Run database migrations if needed
echo "Running database migrations..."
cd /app
python3 -c "
import os
import sys
sys.path.append('/app')

try:
    # Import and run any database initialization
    from backend.models.database import DatabaseManager
    print('Database models initialized')
except Exception as e:
    print(f'Database initialization warning: {e}')
"

# Start the appropriate service based on environment
if [ "$1" = "backend" ]; then
    echo "Starting backend API server..."
    exec uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 4
elif [ "$1" = "worker" ]; then
    echo "Starting Celery worker..."
    exec celery -A backend.celery worker --loglevel=info
elif [ "$1" = "beat" ]; then
    echo "Starting Celery beat scheduler..."
    exec celery -A backend.celery beat --loglevel=info
else
    echo "Starting Nginx and Backend..."
    
    # Start backend in background
    uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 4 &
    
    # Wait a moment for backend to start
    sleep 5
    
    # Start Nginx in foreground
    exec nginx -g "daemon off;"
fi
