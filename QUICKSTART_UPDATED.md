# Quick Start Guide - Updated Implementation

## 🚀 Quick Installation (5 Minutes)

### Step 1: Backend Setup

```powershell
# Navigate to backend
cd backend

# Copy environment template
Copy-Item .env.example .env

# Install Python dependencies (this may take 5-10 minutes due to PyTorch & SBERT)
pip install -r requirements.txt
```

### Step 2: Configure Environment (Optional but Recommended)

Edit `backend\.env` file:

```bash
# For basic testing (without Google CSE):
GOOGLE_API_KEY=  # Leave empty for mock data
GOOGLE_CSE_ID=   # Leave empty for mock data

# For production with real search:
GOOGLE_API_KEY=your_actual_api_key_here
GOOGLE_CSE_ID=your_actual_cse_id_here

# Adjust if needed:
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
DEFAULT_SIMILARITY_THRESHOLD=0.75
RATE_LIMIT_PER_MINUTE=10
```

### Step 3: Start Backend Server

```powershell
# From backend directory
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Loading Sentence-BERT model: paraphrase-multilingual-mpnet-base-v2
INFO:     Sentence-BERT model loaded successfully
INFO:     Plagiarism Detector initialized successfully
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Note**: First startup may take 2-5 minutes to download SBERT model (~500MB)

### Step 4: Frontend Setup (New Terminal)

```powershell
# Navigate to frontend
cd frontend

# Install Node dependencies
npm install

# Start React app
npm start
```

Browser will open at: `http://localhost:3000`

---

## ✅ Verify Installation

### 1. Check API Health

Open browser: `http://localhost:8000/health`

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-15T...",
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

Open: `http://localhost:8000/docs`

You should see the FastAPI interactive documentation.

### 3. Test Frontend

Open: `http://localhost:3000`

You should see the plagiarism detection interface.

---

## 🧪 Quick Test

### Method 1: Via Web Interface

1. Open `http://localhost:3000`
2. Click "Pilih File PDF"
3. Upload a PDF or TXT file
4. Adjust threshold if needed (default: 0.75)
5. Click "Deteksi Plagiarisme"
6. View results

### Method 2: Via API (PowerShell)

```powershell
# Create a test text file
Set-Content -Path "test_sample.txt" -Value @"
Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience. Deep learning is a type of machine learning that uses neural networks with multiple layers. Natural language processing helps computers understand human language.
"@

# Test API endpoint
$headers = @{}
$formData = @{
    file = Get-Item -Path "test_sample.txt"
    threshold = "0.75"
    use_search = "true"
    extract_abstract = "false"
}

Invoke-RestMethod -Uri "http://localhost:8000/api/detect" `
    -Method Post `
    -Form $formData
```

### Method 3: Via curl (if available)

```bash
curl -X POST "http://localhost:8000/api/detect" \
  -F "file=@test_sample.txt" \
  -F "threshold=0.75" \
  -F "use_search=true"
```

---

## 🔍 What's New (Improvements)

### ✅ Real AI Implementation
- **Before**: Mock similarity scores
- **Now**: Real Sentence-BERT semantic analysis

### ✅ Actual Text Segmentation
- **Before**: Hardcoded sample segments
- **Now**: Sliding window with configurable size and overlap

### ✅ Google CSE Integration
- **Before**: Only mock search results
- **Now**: Real Google Custom Search (when configured)

### ✅ Environment Configuration
- **Before**: Hardcoded settings
- **Now**: Full `.env` configuration

### ✅ Security Improvements
- Rate limiting (10 req/min)
- Configurable CORS
- File size validation
- Better error handling

---

## 🐛 Troubleshooting

### Issue: "Import slowapi could not be resolved"

**Solution**:
```powershell
pip install slowapi==0.1.9
```

### Issue: "Failed to load Sentence-BERT model"

**Causes**:
1. No internet connection (model needs to download)
2. Insufficient disk space (~1GB needed)

**Solution**:
```powershell
# Manual download test
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('paraphrase-multilingual-mpnet-base-v2')"
```

### Issue: "CORS Error" in Frontend

**Solution**: Check `backend\.env`:
```bash
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Issue: "Rate limit exceeded"

**Normal behavior**: 10 requests per minute limit
**Solution**: Wait 1 minute or adjust in `.env`:
```bash
RATE_LIMIT_PER_MINUTE=20
```

### Issue: Frontend can't connect to backend

**Check**:
1. Backend is running on port 8000
2. Frontend is using correct API URL
3. No firewall blocking localhost

---

## 📊 Performance Expectations

### First Run:
- Model download: 2-5 minutes
- Model loading: 10-30 seconds
- First detection: 5-10 seconds

### Subsequent Runs:
- Model loading: 5-10 seconds
- Detection: 1-5 seconds per file

### File Size Limits:
- Default: 10MB max
- Configurable in `.env`

---

## 🎯 Testing Checklist

- [ ] Backend starts without errors
- [ ] Health endpoint returns "healthy"
- [ ] SBERT model shows as "loaded"
- [ ] Frontend loads at localhost:3000
- [ ] File upload works
- [ ] Plagiarism detection completes
- [ ] Results display correctly
- [ ] CSV download works
- [ ] Rate limiting triggers after 10 requests

---

## 📝 Next Steps

### For Development:
1. ✅ System is ready for development testing
2. Test with various PDF files
3. Adjust threshold based on results
4. Configure Google CSE for real search

### For Production:
1. Set up production environment variables
2. Configure Google CSE API key
3. Set appropriate CORS origins
4. Consider database integration
5. Set up proper logging/monitoring

---

## 🆘 Need Help?

1. **Check Logs**: `backend/logs/app_*.log`
2. **Health Check**: `http://localhost:8000/health`
3. **API Docs**: `http://localhost:8000/docs`
4. **Review**: `IMPLEMENTATION_NOTES.md`

---

**Updated**: November 15, 2025  
**Status**: ✅ Ready for Testing  
**Version**: 1.0.0 with Full SBERT Integration
