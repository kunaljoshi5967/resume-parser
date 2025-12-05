#!/bin/bash
# Start Streamlit UI

echo "🎨 Starting Streamlit UI..."
echo "UI will be available at: http://localhost:8501"
echo ""
echo "⚠️  Make sure the FastAPI backend is running on http://localhost:8000"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start Streamlit
streamlit run ui/streamlit_app.py
