#!/bin/bash
set -e
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv venv
  ./venv/bin/pip install -r requirements.txt -q
fi

echo "Starting TestFlow at http://localhost:8000"
./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --reload
