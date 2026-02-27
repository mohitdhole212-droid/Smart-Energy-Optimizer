#!/bin/bash
# Quick Start Script for macOS/Linux - Demo Mode
# ===============================================

echo ""
echo "========================================"
echo "  AI Energy Optimizer - Demo Mode"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies
echo "Checking dependencies..."
pip install -q streamlit fastapi uvicorn plotly pandas requests python-dotenv pydantic
echo ""

# Set demo mode
export DEMO_MODE=true

echo "========================================"
echo "  Starting Application"
echo "========================================"
echo ""
echo "Backend API: http://localhost:8000"
echo "Dashboard: http://localhost:8501"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the servers"
echo "========================================"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Stopping servers..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup INT TERM

# Start backend in background
python app_with_demo.py &
BACKEND_PID=$!

# Wait a bit for backend to start
sleep 3

# Start frontend in background
streamlit run enhanced_streamlit_app.py &
FRONTEND_PID=$!

echo ""
echo "Both servers are running!"
echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for user interrupt
wait
