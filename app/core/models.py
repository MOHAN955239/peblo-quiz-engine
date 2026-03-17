
from sqlalchemy import Column,String,Integer,Text,ForeignKey,Boolean,JSON,DateTime,Float
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base

def uid():
    return str(uuid.uuid4())

class SourceDocument(Base):
    __tablename__="documents"
    id=Column(String,primary_key=True,default=uid)
    filename=Column(String)
    grade=Column(Integer)
    subject=Column(String)
    topic=Column(String)
    created_at=Column(DateTime,default=datetime.utcnow)

    chunks=relationship("ContentChunk",back_populates="document")

class ContentChunk(Base):
    __tablename__="chunks"
    id=Column(String,primary_key=True,default=uid)
    document_id=Column(String,ForeignKey("documents.id"))
    chunk_index=Column(Integer)
    text=Column(Text)
    meta=Column(JSON)
    created_at=Column(DateTime,default=datetime.utcnow)

    document=relationship("SourceDocument",back_populates="chunks")
    questions=relationship("QuizQuestion",back_populates="chunk")

class QuizQuestion(Base):
    __tablename__="questions"
    id=Column(String,primary_key=True,default=uid)
    chunk_id=Column(String,ForeignKey("chunks.id"))
    question_text=Column(Text)
    question_type=Column(String)  # MCQ, TRUE_FALSE, FILL_IN_BLANK
    options=Column(JSON)
    correct_answer=Column(String)
    difficulty=Column(String)  # easy, medium, hard
    quality_score=Column(Integer,default=100)
    times_answered=Column(Integer,default=0)
    times_correct=Column(Integer,default=0)
    created_at=Column(DateTime,default=datetime.utcnow)

    chunk=relationship("ContentChunk",back_populates="questions")
    responses=relationship("StudentResponse",back_populates="question")

class Student(Base):
    __tablename__="students"
    id=Column(String,primary_key=True,default=uid)
    name=Column(String)
    current_difficulty=Column(String,default="easy")  # easy, medium, hard
    total_correct=Column(Integer,default=0)
    total_attempted=Column(Integer,default=0)
    accuracy=Column(Float,default=0.0)  # percentage
    created_at=Column(DateTime,default=datetime.utcnow)
    
    responses=relationship("StudentResponse",back_populates="student")

class StudentResponse(Base):
    __tablename__="responses"
    id=Column(String,primary_key=True,default=uid)
    student_id=Column(String,ForeignKey("students.id"))
    question_id=Column(String,ForeignKey("questions.id"))
    selected_answer=Column(String)
    is_correct=Column(Boolean)
    time_taken=Column(Integer)  # seconds
    created_at=Column(DateTime,default=datetime.utcnow)
    
    student=relationship("Student",back_populates="responses")
    question=relationship("QuizQuestion",back_populates="responses")
