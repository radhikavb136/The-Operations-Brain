#!/bin/bash

echo "Starting The Operations Brain Demo..."
echo ""

echo "Step 1: Starting Backend Server..."
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

echo "Waiting for backend to start..."
sleep 5

echo "Step 2: Setting up demo data..."
cd backend
python setup_demo.py
cd ..

echo "Step 3: Starting Frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "Demo Started Successfully!"
echo "========================================"
echo "Backend API: http://localhost:8000"
echo "Frontend:    http://localhost:5173"
echo "API Docs:    http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all servers"
echo ""

# Handle cleanup on exit
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo 'Servers stopped.'" EXIT

wait
