#!/usr/bin/env bash
set -euo pipefail

echo "Setting up AssetVault..."

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

echo "Setting up Python virtual environment..."
cd backend
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -r requirements.txt
cd ..

echo "Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo "Setup complete! Run backend with 'uvicorn app.main:app --reload' and frontend with 'npm start'."
