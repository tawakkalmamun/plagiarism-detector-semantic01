# 🚀 READY TO START - Installation Instructions

## Current Status: ✅ Code Implementation Complete

All code improvements have been successfully implemented. The system is now ready for dependency installation and testing.

---

## ⚠️ Expected Import Warnings

You may see these warnings in VS Code:
```
Import "slowapi" could not be resolved
Import "sentence_transformers" could not be resolved
```

**This is normal!** These packages will be installed in the next step.

---

## 🎯 Next Steps (Choose One):

### Option A: Automated Setup (Recommended) 🌟

Just run this command in PowerShell:

```powershell
.\setup.ps1
```

This will:
- ✅ Check Python and Node.js installation
- ✅ Install all backend dependencies (including slowapi, sentence-transformers, torch)
- ✅ Install all frontend dependencies
- ✅ Create .env configuration file
- ✅ Create necessary directories
- ✅ Display next steps

**Time Required**: 5-10 minutes (depending on internet speed)

---

### Option B: Manual Setup

If you prefer manual installation:

#### 1. Backend Setup (5-10 minutes)
```powershell
cd backend

# Create environment file
Copy-Item .env.example .env

# Install Python dependencies
pip install -r requirements.txt
# This installs:
# - slowapi (rate limiting)
# - sentence-transformers (SBERT AI model)
# - torch (PyTorch ML framework)
# - All other dependencies

cd ..
```

#### 2. Frontend Setup (2-3 minutes)
```powershell
cd frontend

# Install Node dependencies
npm install

cd ..
```

#### 3. Create Directories
```powershell
New-Item -ItemType Directory -Path "backend/uploads" -Force
New-Item -ItemType Directory -Path "backend/results" -Force
New-Item -ItemType Directory -Path "backend/logs" -Force
```

---

## 🏃 Running the System

### Quick Start (One Command):
```powershell
.\start.ps1
```

This opens two PowerShell windows:
- Window 1: Backend API (port 8000)
- Window 2: Frontend React app (port 3000)

Then automatically opens browser to http://localhost:3000

### Manual Start:

**Terminal 1 - Backend:**
```powershell
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm start
```

---

## ✅ Verify Installation

### 1. Check Health Endpoint
Open browser: http://localhost:8000/health

Expected response:
```json
{
  "status": "healthy",
  "services": {
    "api": "running",
    "sbert_model": "loaded",
    "google_cse": "not configured",
    "pdf_processor": "available",
    "rate_limiting": "enabled"
  }
}
```

### 2. Check API Documentation
Open: http://localhost:8000/docs

You should see FastAPI interactive documentation.

### 3. Check Frontend
Open: http://localhost:3000

You should see the plagiarism detection interface.

---

## 🔧 Configuration (Optional)

### For Basic Testing (No Google CSE Required):
The system works out-of-the-box with mock search data. No additional configuration needed!

### For Production (With Real Google Search):
Edit `backend/.env` and add your Google API credentials:

```bash
GOOGLE_API_KEY=your_actual_api_key_here
GOOGLE_CSE_ID=your_actual_cse_id_here
```

Get your API keys from:
- API Key: https://console.cloud.google.com/apis/credentials
- CSE ID: https://programmablesearchengine.google.com/

---

## 📊 What to Expect

### First Startup (Initial Run):
1. **Model Download**: 2-5 minutes
   - Downloads Sentence-BERT model (~500MB)
   - Only happens once
   - Requires internet connection

2. **Model Loading**: 10-30 seconds
   - Loads model into memory
   - Happens every time you start the server

3. **First Detection**: 5-10 seconds
   - Initial model warmup
   - Subsequent detections are faster

### Subsequent Startups:
- Model loading: 5-10 seconds
- Detection: 1-5 seconds per file
- No model download needed

---

## 🧪 Quick Test

Once servers are running:

1. Go to http://localhost:3000
2. Click "Pilih File PDF"
3. Select a PDF or TXT file
4. Click "Deteksi Plagiarisme"
5. View results!

Or use the test file:
```powershell
# Upload test_sample.txt from the root directory
```

---

## 🐛 Troubleshooting

### "Python not found"
Install Python 3.8+ from python.org

### "Node not found"
Install Node.js 16+ from nodejs.org

### "pip install fails"
Try:
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### "SBERT model download fails"
- Check internet connection
- Ensure ~1GB free disk space
- Manual download:
  ```powershell
  python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('paraphrase-multilingual-mpnet-base-v2')"
  ```

### "Port already in use"
Change ports in:
- Backend: `--port 8001` instead of 8000
- Frontend: Set PORT=3001 environment variable

---

## 📚 Documentation

- **Quick Start**: `QUICKSTART_UPDATED.md`
- **Implementation Details**: `IMPLEMENTATION_NOTES.md`
- **Complete Summary**: `IMPLEMENTATION_COMPLETE.md`
- **Original README**: `README.md`

---

## 🎯 Installation Checklist

Before running:
- [ ] Python 3.8+ installed
- [ ] Node.js 16+ installed
- [ ] ~1GB free disk space
- [ ] Internet connection available

To install:
- [ ] Run `.\setup.ps1` OR follow manual steps
- [ ] Wait for all dependencies to install
- [ ] Check for any error messages

To run:
- [ ] Run `.\start.ps1` OR start servers manually
- [ ] Wait for SBERT model to load (first time: 2-5 min)
- [ ] Open http://localhost:3000 in browser
- [ ] Test with a sample file

---

## 🎉 Ready to Go!

**Everything is implemented and ready.**

Just run:
```powershell
.\setup.ps1
```

Then:
```powershell
.\start.ps1
```

**That's it!** 🚀

---

## 📞 Need Help?

If you encounter issues:
1. Check `backend/logs/app_*.log` for error details
2. Visit http://localhost:8000/health to check service status
3. Review error messages in the terminal
4. Consult `IMPLEMENTATION_NOTES.md` for detailed troubleshooting

---

**Status**: ✅ Ready for Installation  
**Next Command**: `.\setup.ps1`  
**Estimated Time**: 5-10 minutes  
**Difficulty**: Easy (automated)

Happy detecting! 🎓🔍
