#!/bin/sh
echo "Waiting for database..."
while ! nc -z postgres 5432; do
  sleep 0.1
done
echo "Database started"

echo "Running migrations..."
alembic upgrade head


echo "Starting application..."
uvicorn src.main:app --host 0.0.0.0 --port 8000