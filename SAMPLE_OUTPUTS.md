# Peblo Quiz Engine - Sample Outputs

This document shows example outputs from the Peblo Quiz Engine API endpoints.

## 1. PDF Ingestion Response

```json
POST /api/ingest
Status: 200 OK

{
  "document_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "chunks": 15,
  "filename": "biology_chapter1.pdf"
}
```

## 2. Student Registration Response

```json
POST /api/register
Status: 200 OK

{
  "id": "student-uuid-1234",
  "name": "Alice Johnson",
  "current_difficulty": "easy",
  "total_correct": 0,
  "total_attempted": 0,
  "accuracy": 0.0
}
```

## 3. Generated Quiz Questions (from LLM)

After ingesting a PDF and generating quiz, questions look like:

```json
[
  {
    "id": "question-uuid-001",
    "question_text": "How many sides does a triangle have?",
    "question_type": "MCQ",
    "options": ["2", "3", "4", "5"],
    "difficulty": "easy",
    "correct_answer": "3"
  },
  {
    "id": "question-uuid-002",
    "question_text": "Photosynthesis is the process by which plants create food from sunlight.",
    "question_type": "TRUE_FALSE",
    "options": ["True", "False"],
    "difficulty": "medium",
    "correct_answer": "True"
  },
  {
    "id": "question-uuid-003",
    "question_text": "The process of water changing from liquid to gas is called _____.",
    "question_type": "FILL_IN_BLANK",
    "options": [],
    "difficulty": "medium",
    "correct_answer": "evaporation"
  },
  {
    "id": "question-uuid-004",
    "question_text": "Which organelle is responsible for energy production in cells?",
    "question_type": "MCQ",
    "options": ["Nucleus", "Mitochondria", "Ribosome", "Chloroplast"],
    "difficulty": "hard",
    "correct_answer": "Mitochondria"
  }
]
```

## 4. Get Quiz Response

```json
GET /api/quiz?difficulty=easy&limit=5
Status: 200 OK

{
  "questions": [
    {
      "id": "question-uuid-001",
      "question_text": "How many sides does a triangle have?",
      "question_type": "MCQ",
      "options": ["2", "3", "4", "5"],
      "difficulty": "easy"
    },
    {
      "id": "question-uuid-005",
      "question_text": "A quadrilateral has four sides.",
      "question_type": "TRUE_FALSE",
      "options": ["True", "False"],
      "difficulty": "easy"
    }
  ]
}
```

## 5. Answer Submission Response

### 5a. Correct Answer

```json
POST /api/submit-answer
Status: 200 OK

{
  "is_correct": true,
  "correct_answer": "3",
  "explanation": "Correct! Your difficulty level is now: medium"
}
```

### 5b. Incorrect Answer

```json
POST /api/submit-answer
Status: 200 OK

{
  "is_correct": false,
  "correct_answer": "Mitochondria",
  "explanation": "Incorrect! Your difficulty level is now: easy"
}
```

## 6. Student Information Response

### After 10 Questions (8 correct, 2 wrong)

```json
GET /api/student/student-uuid-1234
Status: 200 OK

{
  "id": "student-uuid-1234",
  "name": "Alice Johnson",
  "current_difficulty": "medium",
  "total_correct": 8,
  "total_attempted": 10,
  "accuracy": 80.0
}
```

### After 15 Questions (All correct in new difficulty)

```json
GET /api/student/student-uuid-1234
Status: 200 OK

{
  "id": "student-uuid-1234",
  "name": "Alice Johnson",
  "current_difficulty": "hard",
  "total_correct": 13,
  "total_attempted": 15,
  "accuracy": 86.67
}
```

## 7. Student Analytics Response

```json
GET /api/analytics/student/student-uuid-1234
Status: 200 OK

{
  "student_id": "student-uuid-1234",
  "name": "Alice Johnson",
  "current_difficulty": "medium",
  "total_correct": 8,
  "total_attempted": 10,
  "accuracy": "80.00%",
  "responses_count": 10,
  "first_response": "2024-03-17T10:30:00Z",
  "last_response": "2024-03-17T11:15:00Z"
}
```

## 8. Question Analytics Response

```json
GET /api/analytics/questions
Status: 200 OK

{
  "total_questions": 45,
  "by_difficulty": {
    "easy": 15,
    "medium": 20,
    "hard": 10
  },
  "by_type": {
    "MCQ": 25,
    "TRUE_FALSE": 15,
    "FILL_IN_BLANK": 5
  }
}
```

## 9. Health Check Response

```json
GET /health
Status: 200 OK

{
  "status": "ok",
  "message": "Backend is running"
}
```

## 10. Root Endpoint Response

```json
GET /
Status: 200 OK

{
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
```

## 11. Error Responses

### Malformed Request

```json
Status: 422 Unprocessable Entity

{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### Not Found

```json
Status: 404 Not Found

{
  "detail": "Student not found"
}
```

### Server Error

```json
Status: 400 Bad Request

{
  "detail": "Ingestion failed: File is not a valid PDF"
}
```

## 12. Database Schema Dump

### Schema Overview

```sql
-- Documents Table
CREATE TABLE documents (
  id VARCHAR PRIMARY KEY,
  filename VARCHAR,
  grade INTEGER,
  subject VARCHAR,
  topic VARCHAR,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Content Chunks Table
CREATE TABLE chunks (
  id VARCHAR PRIMARY KEY,
  document_id VARCHAR FOREIGN KEY REFERENCES documents(id),
  chunk_index INTEGER,
  text TEXT,
  meta JSON,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Quiz Questions Table
CREATE TABLE questions (
  id VARCHAR PRIMARY KEY,
  chunk_id VARCHAR FOREIGN KEY REFERENCES chunks(id),
  question_text TEXT,
  question_type VARCHAR,  -- MCQ, TRUE_FALSE, FILL_IN_BLANK
  options JSON,
  correct_answer VARCHAR,
  difficulty VARCHAR,  -- easy, medium, hard
  times_answered INTEGER DEFAULT 0,
  times_correct INTEGER DEFAULT 0,
  quality_score INTEGER DEFAULT 100,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Students Table
CREATE TABLE students (
  id VARCHAR PRIMARY KEY,
  name VARCHAR,
  current_difficulty VARCHAR DEFAULT 'easy',
  total_correct INTEGER DEFAULT 0,
  total_attempted INTEGER DEFAULT 0,
  accuracy FLOAT DEFAULT 0.0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Student Responses Table
CREATE TABLE responses (
  id VARCHAR PRIMARY KEY,
  student_id VARCHAR FOREIGN KEY REFERENCES students(id),
  question_id VARCHAR FOREIGN KEY REFERENCES questions(id),
  selected_answer VARCHAR,
  is_correct BOOLEAN,
  time_taken INTEGER,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Sample Data

#### documents
| id | filename | grade | subject | topic | created_at |
|----|----------|-------|---------|-------|------------|
| a1b2c3d4... | biology_ch1.pdf | 3 | Science | Biology | 2024-03-17 10:00:00 |
| b2c3d4e5... | grammar_ch2.pdf | 4 | English | Grammar | 2024-03-17 10:15:00 |

#### questions
| id | chunk_id | question_text | question_type | correct_answer | difficulty |
|----|----|----------|----------------|----------------|------------|
| q001... | c001... | How many sides... | MCQ | 3 | easy |
| q002... | c001... | Photosynthesis... | TRUE_FALSE | True | medium |
| q003... | c002... | What is evaporation | MCQ | Conversion of liquid to gas | hard |

#### students
| id | name | current_difficulty | total_correct | total_attempted | accuracy |
|----|------|-------------------|---------------|-----------------|----------|
| s001... | Alice | medium | 8 | 10 | 80.0 |
| s002... | Bob | easy | 3 | 5 | 60.0 |

#### responses
| id | student_id | question_id | selected_answer | is_correct | time_taken |
|----|-----------|-------------|-----------------|-----------|-----------|
| r001... | s001... | q001... | 3 | true | 15 |
| r002... | s001... | q002... | False | false | 20 |

## Adaptive Difficulty Progression Example

### Student Journey

```
Session 1: Easy Difficulty
├─ Q1: Correct ✅
├─ Q2: Correct ✅
├─ Q3: Correct ✅
├─ Q4: Wrong ❌
└─ Accuracy: 75% → Difficulty → MEDIUM

Session 2: Medium Difficulty
├─ Q1: Correct ✅
├─ Q2: Wrong ❌
├─ Q3: Wrong ❌
├─ Q4: Correct ✅ (50% correct)
└─ Accuracy: 50% → Difficulty → EASY

Session 3: Easy Difficulty
├─ Q1: Correct ✅
├─ Q2: Correct ✅
├─ Q3: Correct ✅
├─ Q4: Correct ✅
└─ Accuracy: 100% → Difficulty → MEDIUM

Session 4: Medium Difficulty
├─ Q1: Correct ✅
├─ Q2: Correct ✅
├─ Q3: Correct ✅
├─ Q4: Correct ✅
├─ Q5: Correct ✅
└─ Accuracy: 100% → Difficulty → HARD
```

## API Integration Example (Python)

```python
# Complete workflow
import requests
import json

BASE_URL = "http://localhost:8000/api"

# 1. Register Student
print("1️⃣ Registering student...")
student_response = requests.post(f"{BASE_URL}/register", json={"name": "Emma"})
student_id = student_response.json()["id"]
print(f"Student ID: {student_id}")

# 2. Get Quiz
print("\n2️⃣ Getting quiz questions...")
quiz_response = requests.get(f"{BASE_URL}/quiz", params={"difficulty": "easy", "limit": 3})
questions = quiz_response.json()["questions"]
for i, q in enumerate(questions, 1):
    print(f"Q{i}: {q['question_text']}")

# 3. Submit Answers
print("\n3️⃣ Submitting answers...")
for idx, question in enumerate(questions):
    answer_response = requests.post(f"{BASE_URL}/submit-answer", json={
        "student_id": student_id,
        "question_id": question["id"],
        "selected_answer": "sample_answer",
        "time_taken": 15
    })
    result = answer_response.json()
    status = "✅" if result["is_correct"] else "❌"
    print(f"Q{idx+1}: {status} {result['explanation']}")

# 4. Get Updated Student Info
print("\n4️⃣ Getting updated student info...")
student_response = requests.get(f"{BASE_URL}/student/{student_id}")
student = student_response.json()
print(f"Difficulty: {student['current_difficulty']}")
print(f"Accuracy: {student['accuracy']}%")

# 5. Get Analytics
print("\n5️⃣ Getting analytics...")
analytics_response = requests.get(f"{BASE_URL}/analytics/student/{student_id}")
analytics = analytics_response.json()
print(json.dumps(analytics, indent=2))
```

Output:
```
1️⃣ Registering student...
Student ID: student-uuid-1234

2️⃣ Getting quiz questions...
Q1: How many sides does a triangle have?
Q2: What is photosynthesis?
Q3: Define evaporation.

3️⃣ Submitting answers...
Q1: ✅ Correct! Your difficulty level is now: medium
Q2: ✅ Correct! Your difficulty level is now: medium
Q3: ❌ Incorrect! Your difficulty level is now: easy

4️⃣ Getting updated student info...
Difficulty: easy
Accuracy: 66.67%

5️⃣ Getting analytics...
{
  "student_id": "student-uuid-1234",
  "name": "Emma",
  "current_difficulty": "easy",
  "total_correct": 2,
  "total_attempted": 3,
  "accuracy": "66.67%",
  "responses_count": 3,
  "first_response": "2024-03-17T10:30:00Z",
  "last_response": "2024-03-17T10:31:00Z"
}
```
