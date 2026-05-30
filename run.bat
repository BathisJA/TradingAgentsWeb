@echo off
echo Starting TradingAgents Web App...

echo Starting Backend in a new window...
start cmd /k "cd backend && venv\Scripts\activate.bat && uvicorn main:app --reload --port 8000"

echo Starting Frontend in a new window...
start cmd /k "cd frontend && npm run dev"

echo Both services have been started in separate windows!
echo Please check the new windows for any errors.
echo Backend will be running on http://localhost:8000
echo Frontend will typically run on http://localhost:5173
