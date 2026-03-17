
# Peblo Quiz Engine - AI-Powered Educational Platform

A sophisticated backend system that ingests educational content from PDFs and generates adaptive quiz questions using LLMs. Built with FastAPI, SQLAlchemy, and LLM integration.

## Features

✅ **PDF Content Ingestion**
- Extract and clean text from PDF files
- Break content into manageable chunks
- Store with metadata (grade, subject, topic)

✅ **AI-Powered Quiz Generation**
- Generate quiz questions using OpenAI, Anthropic, or Google Gemini
- Support for multiple question types: MCQ, True/False, Fill-in-the-blank
- Configurable difficulty levels (easy, medium, hard)

✅ **Adaptive Difficulty System**
- Automatically adjusts quiz difficulty based on student performance
- Tracks accuracy and performance metrics
- Personalized learning experience

✅ **Student Management**
- Register and track students
- Monitor individual student progress
- Detailed analytics and performance metrics

✅ **RESTful API**
- Clean, well-structured endpoints
- Comprehensive error handling
- Request validation with Pydantic

## Architecture

### System Design

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Server                       │
│         (Port 8000, CORS Enabled, Async Support)        │
└──────────────────┬──────────────────────────────────────┘
                   │
        ┌──────────┼──────────┐
        │          │          │
        ▼          ▼          ▼
    ┌──────────┐  ┌──────────┐  ┌──────────────┐
    │ PDF      │  │ Quiz     │  │ LLM Service  │
    │Processor │  │Generator │  │ (OpenAI/     │
    │          │  │          │  │  Anthropic/  │
    │ - Extract│  │ - Uses   │  │  Gemini)     │
    │ - Clean  │  │   LLM    │  │              │
    │ - Meta   │  │          │  └──────────────┘
    └──────────┘  └──────────┘
        │              │
        └──────┬───────┘
               │
        ┌──────▼──────────────────┐
        │  SQLite Database        │
        │  ┌────────────────────┐ │
        │  │ Documents          │ │
        │  │ Chunks             │ │
        │  │ Questions          │ │
        │  │ Students           │ │
        │  │ StudentResponses   │ │
        │  └────────────────────┘ │
        └────────────────────────┘
```

### Data Flow

1. **Ingestion**: PDF → Text Extraction → Text Cleaning → Chunking → Storage
2. **Generation**: Chunks → LLM → Question Generation → Validation → Storage
3. **Quiz Delivery**: Student Query → Database Lookup → Filtering → Response
4. **Answer Processing**: Student Answer → Validation → Stats Update → Difficulty Adjustment

### Database Schema

#### SourceDocument
- `id` (UUID): Primary key
- `filename` (String): Original PDF filename
- `grade` (Integer): Grade level
- `subject` (String): Subject area
- `topic` (String): Topic name
- `created_at` (DateTime): Creation timestamp

#### ContentChunk
- `id` (UUID): Primary key
- `document_id` (FK): Reference to SourceDocument
- `chunk_index` (Integer): Position in document
- `text` (Text): Chunk content
- `meta` (JSON): Additional metadata

#### QuizQuestion
- `id` (UUID): Primary key
- `chunk_id` (FK): Reference to ContentChunk (traceability)
- `question_text` (Text): Question content
- `question_type` (String): MCQ, TRUE_FALSE, FILL_IN_BLANK
- `options` (JSON): Answer options
- `correct_answer` (String): Correct answer
- `difficulty` (String): easy, medium, hard
- `times_answered` (Integer): Total attempts
- `times_correct` (Integer): Correct attempts

#### Student
- `id` (UUID): Primary key
- `name` (String): Student name
- `current_difficulty` (String): Current adaptive level
- `total_correct` (Integer): Correct answers count
- `total_attempted` (Integer): Total attempts
- `accuracy` (Float): Accuracy percentage

#### StudentResponse
- `id` (UUID): Primary key
- `student_id` (FK): Reference to Student
- `question_id` (FK): Reference to QuizQuestion
- `selected_answer` (String): Student's answer
- `is_correct` (Boolean): Correctness flag
- `time_taken` (Integer): Time in seconds

## API Endpoints

### Content Ingestion

```http
POST /api/ingest
Content-Type: multipart/form-data

Parameters:
- file: PDF file
- grade: Grade level (optional, default: 1)
- subject: Subject area (optional, default: "General")
- topic: Topic name (optional, default: "Unknown")

Response:
{
  "document_id": "uuid",
  "chunks": 15,
  "filename": "biology_chapter1.pdf"
}
```

### Quiz Generation

```http
POST /api/generate-quiz/{doc_id}

Response:
{
  "document_id": "uuid",
  "questions_generated": 30
}
```

### Student Registration

```http
POST /api/register
Content-Type: application/json

Request:
{
  "name": "John Doe"
}

Response:
{
  "id": "uuid",
  "name": "John Doe",
  "current_difficulty": "easy",
  "total_correct": 0,
  "total_attempted": 0,
  "accuracy": 0.0
}
```

### Get Quiz Questions

```http
GET /api/quiz?topic=shapes&difficulty=easy&limit=10

Query Parameters:
- student_id: Filter by student's current difficulty
- topic: Filter by topic
- subject: Filter by subject
- difficulty: Filter by difficulty level
- limit: Number of questions (1-50, default: 10)

Response:
{
  "questions": [
    {
      "id": "uuid",
      "question_text": "What is a triangle?",
      "question_type": "MCQ",
      "options": ["A shape", "A number", "A letter"],
      "difficulty": "easy"
    }
  ]
}
```

### Submit Answer (with Adaptive Logic)

```http
POST /api/submit-answer
Content-Type: application/json

Request:
{
  "student_id": "uuid",
  "question_id": "uuid",
  "selected_answer": "A shape",
  "time_taken": 15
}

Response:
{
  "is_correct": true,
  "correct_answer": "A shape",
  "explanation": "Correct! Your difficulty level is now: medium"
}
```

### Get Student Info

```http
GET /api/student/{student_id}

Response:
{
  "id": "uuid",
  "name": "John Doe",
  "current_difficulty": "medium",
  "total_correct": 8,
  "total_attempted": 10,
  "accuracy": 80.0
}
```

### Analytics

```http
GET /api/analytics/student/{student_id}

Response:
{
  "student_id": "uuid",
  "name": "John Doe",
  "current_difficulty": "medium",
  "total_correct": 8,
  "total_attempted": 10,
  "accuracy": "80.00%",
  "responses_count": 10,
  "first_response": "2024-03-17T10:30:00Z",
  "last_response": "2024-03-17T11:15:00Z"
}
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip or conda
- An API key from OpenAI, Anthropic, or Google Gemini (optional but recommended)

### Step 1: Clone and Install Dependencies

```bash
# Clone repository
git clone <your-repo-url>
cd peblo_quiz_engine_fixed

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.\.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your LLM API key
# Example for OpenAI:
# LLM_PROVIDER=openai
# LLM_API_KEY=sk-your-actual-key-here
# LLM_MODEL=gpt-3.5-turbo
```

### Step 3: Run the Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Interactive API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Adaptive Difficulty Algorithm

The system automatically adjusts quiz difficulty based on student performance:

```
Accuracy >= 75%  → Increase difficulty (easy → medium → hard)
Accuracy < 50%   → Decrease difficulty (hard → medium → easy)
50% ≤ Accuracy < 75% → Maintain current difficulty
```

### Example Flow
1. Student starts at **easy** level
2. Answers 3 questions correctly (3/4 = 75%) → Moves to **medium**
3. Answers 2 questions correctly (2/4 = 50%) → Stays at **medium**
4. Answers 1 question correctly (1/4 = 25%) → Moves back to **easy**

## LLM Integration

### Supported Providers

#### OpenAI
```python
LLM_PROVIDER=openai
LLM_API_KEY=sk-...
LLM_MODEL=gpt-3.5-turbo
```

#### Anthropic
```python
LLM_PROVIDER=anthropic
LLM_API_KEY=sk-ant-...
LLM_MODEL=claude-3-sonnet-20240229
```

#### Google Gemini
```python
LLM_PROVIDER=gemini
LLM_API_KEY=AIzaSy...
LLM_MODEL=gemini-pro
```

### Question Generation Process

1. **Text Extraction**: PDFs are processed and cleaned
2. **Chunking**: Large texts split into manageable segments
3. **LLM Prompt**: Systems sends chunk to LLM with instructions
4. **JSON Parsing**: Extracts structured questions
5. **Validation**: Ensures question quality
6. **Storage**: Saves to database with full traceability

## Testing the System

### Using cURL

```bash
# 1. Register student
curl -X POST "http://localhost:8000/api/register" \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice"}'

# 2. Ingest PDF
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@sample.pdf" \
  -F "grade=3" \
  -F "subject=Science" \
  -F "topic=Biology"

# 3. Generate quiz
curl -X POST "http://localhost:8000/api/generate-quiz/{doc_id}"

# 4. Get questions
curl -X GET "http://localhost:8000/api/quiz?difficulty=easy&limit=5"

# 5. Submit answer
curl -X POST "http://localhost:8000/api/submit-answer" \
  -H "Content-Type: application/json" \
  -d '{"student_id": "uuid", "question_id": "uuid", "selected_answer": "answer", "time_taken": 10}'
```

### Using Python

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Register student
response = requests.post(f"{BASE_URL}/register", json={"name": "Bob"})
student_id = response.json()["id"]

# Ingest PDF
with open("sample.pdf", "rb") as f:
    response = requests.post(
        f"{BASE_URL}/ingest",
        files={"file": f},
        data={"grade": 3, "subject": "Science", "topic": "Biology"}
    )
doc_id = response.json()["document_id"]

# Generate quiz
requests.post(f"{BASE_URL}/generate-quiz/{doc_id}")

# Get questions
response = requests.get(f"{BASE_URL}/quiz", params={"difficulty": "easy", "limit": 5})
questions = response.json()["questions"]

# Submit answer
response = requests.post(
    f"{BASE_URL}/submit-answer",
    json={
        "student_id": student_id,
        "question_id": questions[0]["id"],
        "selected_answer": "option1",
        "time_taken": 15
    }
)
result = response.json()
print(f"Correct: {result['is_correct']}")
```

## Sample Outputs

### Generated Questions Example

```json
[
  {
    "question_text": "How many sides does a triangle have?",
    "question_type": "MCQ",
    "options": ["2", "3", "4", "5"],
    "correct_answer": "3",
    "difficulty": "easy"
  },
  {
    "question_text": "Photosynthesis is the process by which plants make food.",
    "question_type": "TRUE_FALSE",
    "options": ["True", "False"],
    "correct_answer": "True",
    "difficulty": "medium"
  },
  {
    "question_text": "The process of water changing from liquid to gas is called _____.",
    "question_type": "FILL_IN_BLANK",
    "options": [],
    "correct_answer": "evaporation",
    "difficulty": "medium"
  }
]
```

## Error Handling

All errors return appropriate HTTP status codes:

- `400 Bad Request`: Invalid input or processing error
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Example error response:
```json
{
  "detail": "Document not found"
}
```

## Optional Enhancements

- [ ] Duplicate question detection
- [ ] Question quality validation
- [ ] Embeddings for similarity search
- [ ] Response caching
- [ ] Rate limiting
- [ ] User authentication
- [ ] Advanced analytics dashboard

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | openai | LLM provider (openai, anthropic, gemini) |
| `LLM_API_KEY` | (required) | API key for LLM provider |
| `LLM_MODEL` | gpt-3.5-turbo | Model name to use |
| `DATABASE_URL` | sqlite:///./peblo.db | Database connection URL |
| `HOST` | 0.0.0.0 | Server host |
| `PORT` | 8000 | Server port |

## Troubleshooting

### LLM not generating questions
- Check if `LLM_API_KEY` is set correctly
- Verify API key has sufficient credits/permissions
- Check network connectivity

### Database errors
- Ensure `DATABASE_URL` is correct
- Delete `peblo.db` to reset database
- Check file permissions in project directory

### Import errors
- Verify all packages installed: `pip install -r requirements.txt`
- Activate virtual environment before running

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT License

## Support

For issues or questions:
1. Check the API documentation at `/docs`
2. Review error messages in server logs
3. Consult the troubleshooting section above

