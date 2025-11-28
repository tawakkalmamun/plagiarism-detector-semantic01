# Start Backend and Frontend Servers
# PowerShell script to run both servers simultaneously

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting Plagiarism Detector" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env exists
if (-not (Test-Path "backend\.env")) {
    Write-Host "⚠ Warning: backend\.env not found!" -ForegroundColor Yellow
    Write-Host "Creating from template..." -ForegroundColor Yellow
    Copy-Item "backend\.env.example" "backend\.env"
    Write-Host "✓ Please edit backend\.env with your configuration" -ForegroundColor Green
    Write-Host ""
}

Write-Host "Starting Backend Server (Port 8000)..." -ForegroundColor Yellow
Write-Host "Note: First startup may take 2-5 minutes to load SBERT model" -ForegroundColor Cyan
Write-Host ""

# Start backend in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
Set-Location '$PWD\backend'
Write-Host 'Backend Server Starting...' -ForegroundColor Green
Write-Host 'Loading Sentence-BERT model (this may take a few minutes on first run)' -ForegroundColor Yellow
Write-Host ''
uvicorn main:app --reload --host 0.0.0.0 --port 8000
"@

Write-Host "✓ Backend server starting in new window" -ForegroundColor Green
Write-Host ""

# Wait a bit for backend to initialize
Write-Host "Waiting for backend to initialize (15 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

Write-Host "Starting Frontend Server (Port 3000)..." -ForegroundColor Yellow
Write-Host ""

# Start frontend in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
Set-Location '$PWD\frontend'
Write-Host 'Frontend Server Starting...' -ForegroundColor Green
Write-Host ''
npm start
"@

Write-Host "✓ Frontend server starting in new window" -ForegroundColor Green
Write-Host ""

# Wait a bit then open browser
Write-Host "Opening browser in 10 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Servers Started!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend API:  http://localhost:8000" -ForegroundColor White
Write-Host "API Docs:     http://localhost:8000/docs" -ForegroundColor White
Write-Host "Health Check: http://localhost:8000/health" -ForegroundColor White
Write-Host "Frontend:     http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "Opening frontend in browser..." -ForegroundColor Cyan
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "To stop servers: Close the PowerShell windows" -ForegroundColor Yellow
Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
