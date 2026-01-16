#!/bin/bash

# Start script for Junaid Fault Detection System

echo "Starting Junaid Fault Detection System..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    uv venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
echo "Checking dependencies..."
uv pip install -r requirements.txt --quiet

# Create data directory
mkdir -p data/urdf

echo ""
echo "========================================="
echo "Starting Backend Server..."
echo "========================================="
echo ""

# Start backend server in background
cd backend
python server.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 3

echo ""
echo "========================================="
echo "Starting Frontend Server..."
echo "========================================="
echo ""

# Start frontend server
cd frontend
python serve.py &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================="
echo "Junaid is ready!"
echo "========================================="
echo ""
echo "Backend API: http://localhost:8000"
echo "Frontend UI: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "Goodbye!"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for processes
wait
