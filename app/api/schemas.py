
from pydantic import BaseModel
from typing import List, Optional

class QuestionSchema(BaseModel):
    id: str
    question_text: str
    question_type: str
    options: Optional[list]
    difficulty: str

class QuizResponseSchema(BaseModel):
    questions: List[QuestionSchema]

class StudentAnswerSubmission(BaseModel):
    student_id: str
    question_id: str
    selected_answer: str
    time_taken: Optional[int] = 0

class StudentAnswerResponse(BaseModel):
    is_correct: bool
    correct_answer: str
    explanation: Optional[str] = None

class StudentRegistration(BaseModel):
    name: str

class StudentInfo(BaseModel):
    id: str
    name: str
    current_difficulty: str
    total_correct: int
    total_attempted: int
    accuracy: float

class IngestionResponse(BaseModel):
    document_id: str
    chunks: int
    filename: str

class QuizGenerationResponse(BaseModel):
    document_id: str
    questions_generated: int
    average_quality_score: Optional[float] = None
