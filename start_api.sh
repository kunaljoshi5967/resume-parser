#!/bin/bash
# Start FastAPI backend server

echo "🚀 Starting FastAPI backend..."
echo "API will be available at: http://localhost:8000"
echo "API docs will be available at: http://localhost:8000/docs"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please copy .env.example to .env and configure your API keys."
    echo ""
    read -p "Press Enter to continue anyway or Ctrl+C to exit..."
fi

# Start uvicorn
uvicorn app.main:app --reload --port 8000 --log-level info
