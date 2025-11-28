# Plagiarism Detector - Installation Script
# PowerShell script for Windows

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Plagiarism Detector Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found! Please install Python 3.8+ first" -ForegroundColor Red
    exit 1
}

# Check Node.js installation
Write-Host "[2/6] Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found! Please install Node.js 16+ first" -ForegroundColor Red
    exit 1
}

# Backend setup
Write-Host ""
Write-Host "[3/6] Setting up Backend..." -ForegroundColor Yellow
Set-Location -Path "backend"

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created. Please edit with your API keys if needed." -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Install Python dependencies
Write-Host "Installing Python dependencies (this may take 5-10 minutes)..." -ForegroundColor Cyan
Write-Host "Note: First-time SBERT model download ~500MB" -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "✓ Python dependencies installed" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to install Python dependencies" -ForegroundColor Red
    Set-Location -Path ".."
    exit 1
}

Set-Location -Path ".."

# Frontend setup
Write-Host ""
Write-Host "[4/6] Setting up Frontend..." -ForegroundColor Yellow
Set-Location -Path "frontend"

Write-Host "Installing Node.js dependencies..." -ForegroundColor Cyan
try {
    npm install
    Write-Host "✓ Node.js dependencies installed" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to install Node.js dependencies" -ForegroundColor Red
    Set-Location -Path ".."
    exit 1
}

Set-Location -Path ".."

# Create directories
Write-Host ""
Write-Host "[5/6] Creating necessary directories..." -ForegroundColor Yellow
$directories = @("backend/uploads", "backend/results", "backend/logs")
foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
        Write-Host "✓ Created $dir" -ForegroundColor Green
    } else {
        Write-Host "✓ $dir already exists" -ForegroundColor Green
    }
}

# Summary
Write-Host ""
Write-Host "[6/6] Installation Summary" -ForegroundColor Yellow
Write-Host "================================" -ForegroundColor Cyan
Write-Host "✓ Backend setup complete" -ForegroundColor Green
Write-Host "✓ Frontend setup complete" -ForegroundColor Green
Write-Host "✓ Directories created" -ForegroundColor Green
Write-Host ""

# Next steps
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Configure Google CSE (optional):" -ForegroundColor White
Write-Host "   Edit backend\.env and add:" -ForegroundColor Gray
Write-Host "   GOOGLE_API_KEY=your_key" -ForegroundColor Gray
Write-Host "   GOOGLE_CSE_ID=your_id" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start Backend Server:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   uvicorn main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start Frontend (new terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm start" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Open browser:" -ForegroundColor White
Write-Host "   http://localhost:3000" -ForegroundColor Gray
Write-Host ""
Write-Host "For detailed instructions, see QUICKSTART_UPDATED.md" -ForegroundColor Yellow
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Setup Complete! 🎉" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
