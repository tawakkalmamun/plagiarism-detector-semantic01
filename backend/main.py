"""
FastAPI Main Application
API Server untuk Sistem Deteksi Plagiarisme Semantik
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import shutil
import uuid
from datetime import datetime
from loguru import logger
import pandas as pd
from dotenv import load_dotenv
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Load environment variables from the backend directory
load_dotenv()

from core.plagiarism_detector import PlagiarismDetector
from core.pdf_processor import PDFProcessor

# Environment validation
def validate_environment():
    """Validate required environment variables"""
    warnings = []
    
    google_api_key = os.getenv("GOOGLE_API_KEY")
    google_cse_id = os.getenv("GOOGLE_CSE_ID")
    
    if not google_api_key or not google_cse_id:
        warnings.append("Google CSE not configured - search functionality will be limited")
        logger.warning("Google CSE API credentials not found. Set GOOGLE_API_KEY and GOOGLE_CSE_ID in .env file")
    else:
        logger.info("Google CSE configuration validated")
    
    return warnings

# Validate environment on startup
env_warnings = validate_environment()

# Configure logger
log_level = os.getenv("LOG_LEVEL", "INFO")
log_rotation = os.getenv("LOG_ROTATION", "1 day")
log_retention = os.getenv("LOG_RETENTION", "7 days")

logger.add(
    "logs/app_{time}.log",
    rotation=log_rotation,
    retention=log_retention,
    level=log_level
)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

# Initialize FastAPI
app = FastAPI(
    title=os.getenv("APP_NAME", "Plagiarism Detection API"),
    description="API untuk Deteksi Plagiarisme Semantik menggunakan Google CSE dan Sentence-BERT",
    version=os.getenv("APP_VERSION", "1.0.0"),
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS Configuration from environment
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000")
allowed_origins = [origin.strip() for origin in cors_origins.split(",")]

logger.info(f"CORS allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
os.makedirs("uploads", exist_ok=True)
os.makedirs("results", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# Initialize processors with environment configuration
try:
    pdf_processor = PDFProcessor(use_pdfplumber=True)
    logger.info("PDF Processor initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize PDF Processor: {str(e)}")
    raise

try:
    default_threshold = float(os.getenv("DEFAULT_SIMILARITY_THRESHOLD", "0.75"))
    default_segment_size = int(os.getenv("DEFAULT_SEGMENT_SIZE", "25"))
    default_overlap = int(os.getenv("DEFAULT_OVERLAP", "5"))
    sbert_model = os.getenv("SBERT_MODEL", "paraphrase-multilingual-mpnet-base-v2")
    
    plagiarism_detector = PlagiarismDetector(
        similarity_threshold=default_threshold,
        segment_size=default_segment_size,
        overlap=default_overlap,
        model_name=sbert_model
    )
    logger.info("Plagiarism Detector initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Plagiarism Detector: {str(e)}")
    raise


# Pydantic Models
class DetectionRequest(BaseModel):
    """Request model untuk deteksi plagiarisme"""
    threshold: Optional[float] = Field(0.75, ge=0.0, le=1.0, description="Similarity threshold")
    use_search: Optional[bool] = Field(True, description="Use Google search")
    extract_abstract: Optional[bool] = Field(False, description="Only analyze abstract section")


class DetectionResponse(BaseModel):
    """Response model untuk hasil deteksi"""
    task_id: str
    filename: str
    status: str
    total_segments: int
    plagiarized_segments: int
    original_segments: int
    plagiarism_percentage: float
    avg_similarity: float
    threshold_used: float
    processing_time: float
    timestamp: str
    details: List[dict]


class HealthResponse(BaseModel):
    """Response untuk health check"""
    status: str
    timestamp: str
    services: dict


# In-memory task storage (dalam production gunakan database)
tasks_storage = {}


# Endpoints
@app.get("/", tags=["General"])
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Plagiarism Detection API",
        "version": "1.0.0",
        "description": "Deteksi Plagiarisme Semantik untuk Skripsi Mahasiswa",
        "documentation": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint with service status"""
    
    # Check services
    services = {
        "api": "running",
        "sbert_model": "loaded" if plagiarism_detector.model else "not loaded",
        "google_cse": "available" if plagiarism_detector.search_service else "not configured",
        "pdf_processor": "available",
        "rate_limiting": "enabled" if os.getenv("RATE_LIMIT_ENABLED", "True") == "True" else "disabled"
    }
    
    # Add warnings if any
    if env_warnings:
        services["warnings"] = env_warnings
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": services
    }


@app.post("/api/detect", tags=["Detection"])
@limiter.limit("10/minute")
async def detect_plagiarism(
    request: Request,
    file: UploadFile = File(..., description="PDF file to analyze"),
    threshold: float = Form(0.75, ge=0.0, le=1.0, description="Similarity threshold"),
    use_search: bool = Form(True, description="Use Google search"),
    extract_abstract: bool = Form(False, description="Only analyze abstract")
):
    """
    Endpoint utama untuk deteksi plagiarisme
    
    Rate Limit: 10 requests per minute
    
    Args:
        file: PDF file upload
        threshold: Threshold kemiripan (0.0 - 1.0)
        use_search: Gunakan Google search atau tidak
        extract_abstract: Hanya analisis abstrak atau full text
        
    Returns:
        Detection result dengan detail per segment
    """
    
    task_id = str(uuid.uuid4())
    start_time = datetime.now()
    
    logger.info(f"New detection task: {task_id} for file: {file.filename}")
    
    # Validate file type
    if not (file.filename.endswith('.pdf') or file.filename.endswith('.txt')):
        logger.warning(f"Invalid file type: {file.filename}")
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")
    
    # Check file size
    max_size = int(os.getenv("MAX_FILE_SIZE_MB", "10")) * 1024 * 1024
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > max_size:
        logger.warning(f"File too large: {file_size} bytes")
        raise HTTPException(status_code=400, detail=f"File size exceeds {max_size // (1024*1024)}MB limit")
    
    # Save uploaded file
    upload_path = f"uploads/{task_id}_{file.filename}"
    try:
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        logger.info(f"File saved: {upload_path} ({file_size} bytes)")
    except IOError as e:
        logger.error(f"IO error saving file: {e}")
        raise HTTPException(status_code=500, detail="Error saving file - disk I/O error")
    except Exception as e:
        logger.error(f"Unexpected error saving file: {e}")
        raise HTTPException(status_code=500, detail="Error saving file")
    
    # Process PDF
    try:
        # Validate PDF
        if not pdf_processor.validate_pdf(upload_path):
            raise HTTPException(status_code=400, detail="Invalid PDF file")
        
        # Extract text
        if file.filename.endswith('.txt'):
            # Handle text files
            try:
                with open(upload_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            except UnicodeDecodeError:
                # Try with different encoding if UTF-8 fails
                with open(upload_path, 'r', encoding='latin-1') as f:
                    text = f.read()
        else:
            # Handle PDF files
            if extract_abstract:
                text = pdf_processor.extract_abstract(upload_path)
                if not text:
                    raise HTTPException(status_code=400, detail="Abstract not found in PDF")
            else:
                text = pdf_processor.extract_text(upload_path)
        
        # Clean text
        text = pdf_processor.clean_extracted_text(text)
        
        logger.info(f"Text extracted: {len(text)} characters")
        
        # Update detector threshold
        plagiarism_detector.similarity_threshold = threshold
        
        # Detect plagiarism
        result = plagiarism_detector.detect_plagiarism(text, use_search=use_search)
        
        # Calculate processing time
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # Prepare response
        response = {
            "task_id": task_id,
            "filename": file.filename,
            "status": "completed",
            "total_segments": result['total_segments'],
            "plagiarized_segments": result['plagiarized_segments'],
            "original_segments": result['original_segments'],
            "plagiarism_percentage": result['plagiarism_percentage'],
            "avg_similarity": result['avg_similarity'],
            "threshold_used": result['threshold_used'],
            "processing_time": round(processing_time, 2),
            "timestamp": end_time.isoformat(),
            "details": result['details']
        }
        
        # Store result
        tasks_storage[task_id] = response
        
        # Save to CSV
        csv_path = f"results/{task_id}_results.csv"
        save_results_to_csv(result['details'], csv_path, file.filename)
        
        logger.info(f"Detection completed: {task_id} ({processing_time:.2f}s)")
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except RuntimeError as e:
        logger.error(f"Runtime error: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error processing file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    
    finally:
        # Cleanup uploaded file
        try:
            if os.path.exists(upload_path):
                os.remove(upload_path)
                logger.info(f"Cleanup: {upload_path}")
        except:
            pass


@app.get("/api/result/{task_id}", tags=["Detection"])
async def get_result(task_id: str):
    """
    Mendapatkan hasil deteksi berdasarkan task_id
    
    Args:
        task_id: ID task yang ingin dicari
        
    Returns:
        Detection result
    """
    if task_id not in tasks_storage:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return tasks_storage[task_id]


@app.get("/api/download/{task_id}", tags=["Detection"])
async def download_result(task_id: str):
    """
    Download hasil deteksi dalam format CSV
    
    Args:
        task_id: ID task
        
    Returns:
        CSV file
    """
    csv_path = f"results/{task_id}_results.csv"
    
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Result file not found")
    
    return FileResponse(
        path=csv_path,
        filename=f"plagiarism_report_{task_id}.csv",
        media_type="text/csv"
    )


@app.post("/api/detect-text", tags=["Detection"])
async def detect_text(
    text: str = Form(..., description="Text to analyze"),
    threshold: float = Form(0.75, ge=0.0, le=1.0),
    use_search: bool = Form(True)
):
    """
    Deteksi plagiarisme dari raw text (bukan PDF)
    
    Args:
        text: Teks yang akan dianalisis
        threshold: Similarity threshold
        use_search: Gunakan Google search
        
    Returns:
        Detection result
    """
    task_id = str(uuid.uuid4())
    start_time = datetime.now()
    
    logger.info(f"New text detection task: {task_id}")
    
    if len(text) < 50:
        raise HTTPException(status_code=400, detail="Text too short (minimum 50 characters)")
    
    try:
        # Update threshold
        plagiarism_detector.similarity_threshold = threshold
        
        # Detect
        result = plagiarism_detector.detect_plagiarism(text, use_search=use_search)
        
        # Processing time
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        # Response
        response = {
            "task_id": task_id,
            "filename": "text_input",
            "status": "completed",
            "total_segments": result['total_segments'],
            "plagiarized_segments": result['plagiarized_segments'],
            "original_segments": result['original_segments'],
            "plagiarism_percentage": result['plagiarism_percentage'],
            "avg_similarity": result['avg_similarity'],
            "threshold_used": result['threshold_used'],
            "processing_time": round(processing_time, 2),
            "timestamp": end_time.isoformat(),
            "details": result['details']
        }
        
        tasks_storage[task_id] = response
        
        return response
        
    except Exception as e:
        logger.error(f"Error detecting text: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tasks", tags=["Detection"])
async def list_tasks():
    """
    List semua detection tasks yang tersimpan
    
    Returns:
        List of tasks
    """
    tasks = []
    for task_id, result in tasks_storage.items():
        tasks.append({
            "task_id": task_id,
            "filename": result.get("filename"),
            "timestamp": result.get("timestamp"),
            "plagiarism_percentage": result.get("plagiarism_percentage"),
            "status": result.get("status")
        })
    
    return {"total_tasks": len(tasks), "tasks": tasks}


@app.delete("/api/task/{task_id}", tags=["Detection"])
async def delete_task(task_id: str):
    """
    Hapus task dan hasil deteksi
    
    Args:
        task_id: ID task yang akan dihapus
    """
    if task_id not in tasks_storage:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Remove from storage
    del tasks_storage[task_id]
    
    # Remove CSV file
    csv_path = f"results/{task_id}_results.csv"
    if os.path.exists(csv_path):
        os.remove(csv_path)
    
    return {"message": "Task deleted successfully", "task_id": task_id}


# Helper Functions
def save_results_to_csv(details: List[dict], csv_path: str, filename: str):
    """
    Menyimpan hasil deteksi ke CSV file
    
    Args:
        details: List hasil deteksi per segment
        csv_path: Path untuk save CSV
        filename: Nama file asli
    """
    try:
        # Prepare data
        data = []
        for item in details:
            data.append({
                'segment_id': item['segment_id'],
                'segment_text': item['segment_text'],
                'word_count': item['word_count'],
                'best_match': item['best_match'] or '',
                'similarity_score': item['similarity_score'],
                'label': item['label'],
                'source_url': item['source_url'] or '',
                'source_title': item['source_title'] or ''
            })
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Save to CSV
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        
        logger.info(f"Results saved to CSV: {csv_path}")
        
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")


# Startup event
@app.on_event("startup")
async def startup_event():
    """Actions on startup"""
    logger.info("=" * 50)
    logger.info("Plagiarism Detection API Starting...")
    logger.info("=" * 50)
    logger.info(f"SBERT Model: Loaded")
    logger.info(f"Google CSE: {'Configured' if plagiarism_detector.search_service else 'Not Configured'}")
    logger.info("API Ready!")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Actions on shutdown"""
    logger.info("API Shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
