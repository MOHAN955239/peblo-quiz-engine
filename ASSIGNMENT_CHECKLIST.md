# Assignment Requirements Checklist

## Summary
Your current code has a **solid foundation** but is **missing critical components** required by the assignment. Below is a detailed breakdown:

---

## 1. CONTENT INGESTION ✅ PARTIALLY IMPLEMENTED

### Requirements:
- Accept PDF file and extract text
- Clean the text
- Break content into manageable segments/chunks
- Extract metadata (grade, subject, topic)

### Current Status:
✅ **DONE:**
- `pdf_processor.py` - Extracts text from PDF using PyMuPDF
- `text_chunker.py` - Breaks content into chunks (1000 char size)
- `/ingest` endpoint accepts PDF upload

❌ **MISSING:**
- **Text cleaning** - No removing special characters, extra whitespace, etc.
- **Metadata extraction** - Grade, subject, topic are hardcoded as `1, "unknown", "unknown"`
- **Should ask user** for grade/subject/topic during ingestion or extract from filename/PDF metadata

### Code Issue:
```python
doc=SourceDocument(filename=file.filename,grade=1,subject="unknown",topic="unknown")
# ❌ Should be user-provided or extracted
```

---

## 2. STRUCTURED STORAGE ✅ WELL IMPLEMENTED

### Requirements:
- Store extracted content in database
- Schema support: documents, chunks, questions, student answers

### Current Status:
✅ **EXCELLENT:**
- SQLite database properly configured
- SourceDocument model - stores PDF metadata
- ContentChunk model - stores text segments with document_id relationship
- QuizQuestion model - stores questions with chunk_id (traceability) ✅
- Student model - stores student info
- StudentResponse model - tracks answers

✅ **Features:**
- UUID primary keys
- Proper relationships between tables
- JSON field for metadata
- Quality score field for questions

---

## 3. QUIZ GENERATION ❌ CRITICAL - NOT IMPLEMENTED

### Requirements:
- Use LLM to generate quiz questions
- Support 3 question types: MCQ, True/False, Fill in the blank
- Maintain traceability to source chunk
- Assign difficulty levels

### Current Status:
❌ **MAJOR ISSUE:**
```python
# generator.py - Only returns MOCK questions
def generate(self, text):
    return [{
        "question_text": "What is mentioned in the text?",
        "question_type": "TRUE_FALSE",
        "options": ["True", "False"],
        "correct_answer": "True",
        "difficulty": "easy"
    }]
```

❌ **PROBLEMS:**
1. **No LLM integration** - No OpenAI, Anthropic, or Google Gemini API calls
2. **No real question generation** - Returns hardcoded mock question
3. **Only one type** - Only TRUE_FALSE, missing MCQ and "Fill in the blank"
4. **Not using LLM_API_KEY** - Config has `LLM_API_KEY` but never used
5. **No prompt engineering** - No instructions to LLM about format/style

---

## 4. QUIZ RETRIEVAL API ✅ PARTIALLY IMPLEMENTED

### Requirements:
```
GET /quiz?topic=shapes&difficulty=easy
```
Should filter by topic and difficulty

### Current Status:
✅ **Endpoint exists:** `/quiz`

❌ **INCOMPLETE:**
```python
@router.get("/quiz")
def quiz(db: Session=Depends(get_db)):
    q=db.query(QuizQuestion).limit(10).all()
    return {"questions":[...]}
```
- ❌ No query parameters for `topic`, `difficulty`, `subject`
- ❌ Always returns first 10 questions, no filtering
- ❌ Should join with chunks and documents to filter by topic

---

## 5. STUDENT ANSWER SUBMISSION ❌ NOT IMPLEMENTED

### Requirements:
```
POST /submit-answer
{
  "student_id": "S001",
  "question_id": "Q12",
  "selected_answer": "3"
}
```

### Current Status:
❌ **MISSING COMPLETELY**
- No `/submit-answer` endpoint
- StudentResponse model exists but not used
- No logic to check if answer is correct
- No validation

---

## 6. ADAPTIVE DIFFICULTY ❌ NOT IMPLEMENTED

### Requirements:
- Correct answer → difficulty increases
- Incorrect answer → difficulty decreases
- Adjust quiz difficulty based on performance

### Current Status:
❌ **MISSING COMPLETELY**
- Student model has `difficulty` field but it's never updated
- No logic to track correct/incorrect answers
- No endpoint to get student's current difficulty level
- No algorithm to increase/decrease difficulty

---

## 7. API ENDPOINTS

### Summary:
| Endpoint | Status | Notes |
|----------|--------|-------|
| POST /ingest | ✅ Implemented | Works but metadata is hardcoded |
| POST /generate-quiz/{doc_id} | ✅ Implemented | Works but generates mock questions |
| GET /quiz | ✅ Partial | Missing filters for topic/difficulty |
| POST /submit-answer | ❌ Missing | **CRITICAL** |
| GET /health | ✅ Bonus | Not required |

---

## 8. TECHNOLOGY SETUP

### Database:
✅ SQLite configured correctly

### Backend Framework:
✅ FastAPI properly set up

### LLM Integration:
❌ **Missing** - Need to choose and integrate:
- OpenAI API
- Anthropic Claude
- Google Gemini
- Or equivalent

### Environment Variables:
❌ **.env and .env.example missing**
```
# Should have:
LLM_API_KEY=your_key_here
DATABASE_URL=sqlite:///./peblo.db
LLM_PROVIDER=openai  # or anthropic, gemini
LLM_MODEL=gpt-3.5-turbo
```

---

## 9. DOCUMENTATION

### README:
✅ **Exists** but very basic
```
Peblo Quiz Engine (Backend)

Run:
pip install -r requirements.txt
uvicorn app.main:app --reload

Endpoints:
POST /api/ingest
POST /api/generate-quiz/{doc_id}
GET /api/quiz
```

❌ **MISSING:**
- Architecture explanation
- Data flow diagram
- How to test endpoints
- How to configure LLM
- Example API requests/responses
- Database schema explanation

---

## 10. SUBMISSION REQUIREMENTS

| Item | Status |
|------|--------|
| GitHub Repository | ⏳ Need to create |
| Setup Instructions | ❌ Incomplete |
| .env.example | ❌ Missing |
| README with architecture | ❌ Basic |
| Sample outputs (JSON, questions) | ❌ Missing |
| Demo Video (5-10 min) | ❌ Not made |

---

## CRITICAL GAPS - Must Implement

### 🔴 HIGHEST PRIORITY (Assignment-Breaking):
1. **LLM Integration** - generator.py must call actual LLM (OpenAI/Anthropic/Gemini)
2. **POST /submit-answer endpoint** - Complete missing endpoint
3. **Adaptive difficulty logic** - Implement difficulty adjustment algorithm
4. **.env.example and LLM key usage** - Configure environment variables

### 🟡 HIGH PRIORITY:
1. Quiz retrieval filtering (topic, difficulty, subject)
2. Multiple question types (MCQ, True/False, Fill in blank)
3. Text cleaning in PDF processor
4. Metadata extraction from PDFs
5. Proper README with architecture

### 🟢 NICE TO HAVE:
1. Duplicate question detection
2. Question validation
3. Embeddings for similarity
4. Caching
5. Evaluation/quality scoring logic

---

## NEXT STEPS

Your code is **~40% complete**. You must implement:

1. **Today/ASAP:**
   - Get API key (OpenAI/Anthropic/Gemini)
   - Implement real LLM integration in generator.py
   - Add POST /submit-answer endpoint
   - Add adaptive difficulty logic
   - Add .env.example

2. **This week:**
   - Fix quiz endpoint with filters
   - Improve README with architecture
   - Test all endpoints with PDFs
   - Create demo video

3. **Nice to have:**
   - Better question generation (multiple types)
   - Text cleaning
   - Metadata extraction

---

## Questions to Address:

1. **Which LLM will you use?** (OpenAI? Anthropic? Google?)
2. **How will you improve question generation?** (Better prompts, validation?)
3. **What's your difficulty adjustment algorithm?** (Threshold-based? ELO rating?)
4. **Do you have API keys ready?** (Or will you use mock for demo?)

---

## Code Quality Notes:

✅ **Good:**
- Clean folder structure
- Proper use of FastAPI
- Database relationships well defined
- Separation of concerns (pdf_processor, text_chunker, generator)

❌ **Needs Work:**
- No error handling (what if PDF is corrupted?)
- No input validation
- No logging
- Limited docstrings
- Mock questions instead of real implementation
