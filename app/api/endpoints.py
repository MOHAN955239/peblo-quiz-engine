
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import tempfile, os
from typing import Optional

from app.core.database import get_db
from app.core.models import SourceDocument, ContentChunk, QuizQuestion, Student, StudentResponse
from app.ingestion.pdf_processor import PDFProcessor
from app.ingestion.text_chunker import TextChunker
from app.quiz.generator import QuizGenerator
from app.core.adaptive_service import AdaptiveDifficultyService
from app.api.schemas import (
    QuestionSchema, QuizResponseSchema, StudentAnswerSubmission, 
    StudentAnswerResponse, StudentRegistration, StudentInfo, 
    IngestionResponse, QuizGenerationResponse
)

router = APIRouter()

pdf = PDFProcessor()
chunker = TextChunker()
gen = QuizGenerator()
adaptive = AdaptiveDifficultyService()

# ==================== INGESTION ENDPOINTS ====================

@router.post("/ingest", response_model=IngestionResponse)
async def ingest(
    file: UploadFile = File(...), 
    grade: int = Query(1),
    subject: str = Query("General"),
    topic: str = Query("Unknown"),
    db: Session = Depends(get_db)
):
    """Ingest a PDF file and extract content into chunks"""
    try:
        tmp = tempfile.NamedTemporaryFile(delete=False)
        tmp.write(await file.read())
        tmp.close()

        # Extract and clean text
        text = pdf.extract(tmp.name)
        chunks = chunker.chunk(text)

        # Store document
        doc = SourceDocument(
            filename=file.filename,
            grade=grade,
            subject=subject,
            topic=topic
        )
        db.add(doc)
        db.flush()

        # Store chunks
        for c in chunks:
            db.add(ContentChunk(
                document_id=doc.id,
                chunk_index=c["index"],
                text=c["text"],
                meta={"subject": subject, "topic": topic}
            ))

        db.commit()
        os.unlink(tmp.name)

        return IngestionResponse(
            document_id=doc.id,
            chunks=len(chunks),
            filename=file.filename
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ingestion failed: {str(e)}")

# ==================== QUIZ GENERATION ENDPOINTS ====================

@router.post("/generate-quiz/{doc_id}", response_model=QuizGenerationResponse)
def generate_quiz(doc_id: str, db: Session = Depends(get_db)):
    """Generate quiz questions from ingested document with quality scoring"""
    try:
        chunks = db.query(ContentChunk).filter(ContentChunk.document_id == doc_id).all()
        if not chunks:
            raise HTTPException(status_code=404, detail="Document not found")
        
        total = 0
        quality_scores = []
        
        for c in chunks:
            # Generate 2 questions per chunk
            questions_data = gen.generate(c.text, num_questions=2)
            
            for q in questions_data:
                # Extract quality score if available
                quality_score = q.get("quality_score", 50)
                quality_scores.append(quality_score)
                
                db.add(QuizQuestion(
                    chunk_id=c.id,
                    question_text=q["question_text"],
                    question_type=q.get("question_type", "MCQ"),
                    options=q.get("options"),
                    correct_answer=q["correct_answer"],
                    difficulty=q.get("difficulty", "easy"),
                    quality_score=int(quality_score)
                ))
                total += 1

        db.commit()
        
        # Calculate average quality score
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        return {
            "document_id": doc_id,
            "questions_generated": total,
            "average_quality_score": round(avg_quality, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Generation failed: {str(e)}")

# ==================== QUIZ RETRIEVAL ENDPOINTS ====================

@router.get("/quiz", response_model=QuizResponseSchema)
def get_quiz(
    student_id: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get quiz questions with filtering options"""
    try:
        query = db.query(QuizQuestion)
        
        # Filter by topic if provided
        if topic:
            query = query.join(ContentChunk).filter(ContentChunk.meta['topic'].astext == topic)
        
        # Filter by subject if provided
        if subject:
            query = query.join(ContentChunk).filter(ContentChunk.meta['subject'].astext == subject)
        
        # Filter by difficulty or use student's current difficulty
        if student_id:
            student = db.query(Student).filter(Student.id == student_id).first()
            if student:
                difficulty = student.current_difficulty
        
        if difficulty:
            query = query.filter(QuizQuestion.difficulty == difficulty)
        
        questions = query.limit(limit).all()
        
        question_schemas = [
            QuestionSchema(
                id=q.id,
                question_text=q.question_text,
                question_type=q.question_type,
                options=q.options,
                difficulty=q.difficulty
            )
            for q in questions
        ]
        
        return QuizResponseSchema(questions=question_schemas)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Quiz retrieval failed: {str(e)}")

# ==================== STUDENT MANAGEMENT ====================

@router.post("/register", response_model=StudentInfo)
def register_student(data: StudentRegistration, db: Session = Depends(get_db)):
    """Register a new student"""
    try:
        student = Student(name=data.name, current_difficulty="easy")
        db.add(student)
        db.commit()
        db.refresh(student)
        
        return StudentInfo(
            id=student.id,
            name=student.name,
            current_difficulty=student.current_difficulty,
            total_correct=student.total_correct,
            total_attempted=student.total_attempted,
            accuracy=student.accuracy
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Registration failed: {str(e)}")

@router.get("/student/{student_id}", response_model=StudentInfo)
def get_student(student_id: str, db: Session = Depends(get_db)):
    """Get student information and stats"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return StudentInfo(
        id=student.id,
        name=student.name,
        current_difficulty=student.current_difficulty,
        total_correct=student.total_correct,
        total_attempted=student.total_attempted,
        accuracy=student.accuracy
    )

# ==================== ANSWER SUBMISSION & ADAPTIVE LOGIC ====================

@router.post("/submit-answer", response_model=StudentAnswerResponse)
def submit_answer(
    submission: StudentAnswerSubmission,
    db: Session = Depends(get_db)
):
    """Submit student answer and get feedback with adaptive difficulty adjustment"""
    try:
        # Get student and question
        student = db.query(Student).filter(Student.id == submission.student_id).first()
        question = db.query(QuizQuestion).filter(QuizQuestion.id == submission.question_id).first()
        
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Check if answer is correct
        is_correct = submission.selected_answer.lower() == question.correct_answer.lower()
        
        # Record response
        response = StudentResponse(
            student_id=student.id,
            question_id=question.id,
            selected_answer=submission.selected_answer,
            is_correct=is_correct,
            time_taken=submission.time_taken
        )
        db.add(response)
        
        # Update question stats
        question.times_answered += 1
        if is_correct:
            question.times_correct += 1
        
        # Update student stats and adjust difficulty (ADAPTIVE LOGIC)
        adaptive.update_student_stats(student, is_correct)
        
        db.commit()
        
        return StudentAnswerResponse(
            is_correct=is_correct,
            correct_answer=question.correct_answer,
            explanation=f"{'Correct!' if is_correct else 'Incorrect!'} Your difficulty level is now: {student.current_difficulty}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Answer submission failed: {str(e)}")

# ==================== ANALYTICS ENDPOINTS ====================

@router.get("/analytics/student/{student_id}")
def get_student_analytics(student_id: str, db: Session = Depends(get_db)):
    """Get detailed analytics for a student"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    responses = db.query(StudentResponse).filter(StudentResponse.student_id == student_id).all()
    
    return {
        "student_id": student.id,
        "name": student.name,
        "current_difficulty": student.current_difficulty,
        "total_correct": student.total_correct,
        "total_attempted": student.total_attempted,
        "accuracy": f"{student.accuracy:.2f}%",
        "responses_count": len(responses),
        "first_response": min([r.created_at for r in responses]).isoformat() if responses else None,
        "last_response": max([r.created_at for r in responses]).isoformat() if responses else None
    }

@router.get("/analytics/questions")
def get_question_analytics(db: Session = Depends(get_db)):
    """Get analytics for all questions"""
    questions = db.query(QuizQuestion).all()
    
    return {
        "total_questions": len(questions),
        "by_difficulty": {
            "easy": len([q for q in questions if q.difficulty == "easy"]),
            "medium": len([q for q in questions if q.difficulty == "medium"]),
            "hard": len([q for q in questions if q.difficulty == "hard"])
        },
        "by_type": {
            "MCQ": len([q for q in questions if q.question_type == "MCQ"]),
            "TRUE_FALSE": len([q for q in questions if q.question_type == "TRUE_FALSE"]),
            "FILL_IN_BLANK": len([q for q in questions if q.question_type == "FILL_IN_BLANK"])
        }
    }

# ==================== QUALITY & VALIDATION ENDPOINTS ====================

@router.get("/quality/statistics")
def get_quality_statistics(db: Session = Depends(get_db)):
    """Get question quality statistics"""
    from app.quiz.question_evaluator import DatabaseQuestionAnalyzer
    
    try:
        stats = DatabaseQuestionAnalyzer.get_quality_statistics(db)
        return {
            "status": "success",
            **stats
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Quality analysis failed: {str(e)}")

@router.get("/quality/duplicates")
def detect_duplicate_questions(threshold: float = Query(0.75, ge=0.0, le=1.0), db: Session = Depends(get_db)):
    """Detect duplicate questions in database"""
    from app.quiz.question_evaluator import DatabaseQuestionAnalyzer
    
    try:
        duplicates = DatabaseQuestionAnalyzer.detect_duplicates_in_db(db, threshold)
        return {
            "status": "success",
            "threshold": threshold,
            "duplicates_found": len(duplicates),
            "duplicates": duplicates
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Duplicate detection failed: {str(e)}")

@router.get("/quality/low-quality")
def get_low_quality_questions(threshold: int = Query(60, ge=0, le=100), db: Session = Depends(get_db)):
    """Get questions below quality threshold"""
    try:
        low_quality = db.query(QuizQuestion).filter(
            QuizQuestion.quality_score < threshold
        ).all()
        
        return {
            "status": "success",
            "threshold": threshold,
            "low_quality_count": len(low_quality),
            "questions": [
                {
                    "id": q.id,
                    "question_text": q.question_text[:100] + "...",
                    "quality_score": q.quality_score,
                    "difficulty": q.difficulty
                }
                for q in low_quality
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Low quality query failed: {str(e)}")

@router.post("/quality/validate-question")
def validate_single_question(question: dict, db: Session = Depends(get_db)):
    """Validate a single question"""
    from app.quiz.question_evaluator import QuestionEvaluationService
    
    try:
        evaluator = QuestionEvaluationService()
        
        # Get existing questions for duplicate check
        existing_questions = db.query(QuizQuestion).all()
        existing_dicts = [
            {
                "question_text": q.question_text,
                "question_type": q.question_type,
                "options": q.options,
                "correct_answer": q.correct_answer,
                "difficulty": q.difficulty
            }
            for q in existing_questions
        ]
        
        # Evaluate
        evaluation = evaluator.evaluate_question(question, existing_dicts)
        
        return {
            "status": "success",
            **evaluation
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e)}")

@router.get("/cache/stats")
def get_cache_statistics():
    """Get cache statistics"""
    from app.core.cache import quiz_cache
    
    return {
        "status": "success",
        "cache_stats": quiz_cache.get_stats()
    }

@router.post("/cache/clear")
def clear_cache():
    """Clear entire cache"""
    from app.core.cache import quiz_cache
    
    quiz_cache.clear_all()
    return {
        "status": "success",
        "message": "Cache cleared"
    }

