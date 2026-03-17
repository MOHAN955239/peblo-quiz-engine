
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn

from app.core.database import Base, engine, get_db
from app.api.endpoints import router

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Peblo Quiz Engine",
    description="AI-powered educational content ingestion and adaptive quiz platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["Quiz Engine"])

@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Health check endpoint"""
    try:
        # Use text() wrapper for raw SQL in SQLAlchemy 2.0+
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        return {"status": "ok", "message": "Backend is running"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "name": "Peblo Quiz Engine",
        "version": "1.0.0",
        "description": "AI-powered educational content ingestion and adaptive quiz platform",
        "docs": "/docs",
        "endpoints": {
            "ingest_pdf": "POST /api/ingest",
            "generate_quiz": "POST /api/generate-quiz/{doc_id}",
            "get_quiz": "GET /api/quiz",
            "register_student": "POST /api/register",
            "submit_answer": "POST /api/submit-answer",
            "student_info": "GET /api/student/{student_id}",
            "analytics": "GET /api/analytics/student/{student_id}"
        }
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
