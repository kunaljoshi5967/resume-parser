# Resume Parser - Take-Home Assignment

A resume parsing system that extracts key information from uploaded resumes (PDF/DOCX format) using LLM and provides both REST API and web interface.

## Features

- Extract contact information, work experience, education, skills, and certifications
- FastAPI REST API with two endpoints
- Streamlit web interface for easy file upload and result viewing
- LLM-powered extraction (supports OpenAI, Anthropic Claude, or Ollama)
- Proper error handling and validation
- Structured logging
- Auto-generated API documentation

## Tech Stack

- **FastAPI**: REST API framework
- **Streamlit**: Web UI
- **PyMuPDF**: PDF extraction
- **python-docx**: DOCX extraction
- **OpenAI/Anthropic/Ollama**: LLM integration
- **Pydantic**: Data validation
- **Loguru**: Structured logging

## Project Structure

```
resume-parser/
├── README.md
├── requirements.txt
├── .env.example
├── app/
│   ├── main.py              # FastAPI app
│   ├── models.py            # Pydantic models
│   ├── services/
│   │   ├── parser.py        # Resume parsing logic
│   │   └── llm_service.py   # LLM integration
│   └── utils/
│       └── logger.py
├── ui/
│   └── streamlit_app.py
└── data/
    └── uploads/             # Store uploaded files
```

## Setup Instructions

### 1. Clone/Download the Project

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add your LLM API key:

```env
# Choose one:
OPENAI_API_KEY=your_openai_api_key_here
# ANTHROPIC_API_KEY=your_anthropic_api_key_here
# Or use OLLAMA for local models (no API key needed)

LLM_PROVIDER=openai  # Options: openai, anthropic, ollama
LLM_MODEL=gpt-3.5-turbo  # or gpt-4, claude-3-sonnet-20240229, llama2, etc.
```

### 5. Run the FastAPI Backend

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### 6. Run the Streamlit UI (in a separate terminal)

```bash
streamlit run ui/streamlit_app.py
```

The UI will be available at: `http://localhost:8501`

## API Endpoints

### POST /api/upload

Upload a resume file (PDF or DOCX) for processing.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: `file` (PDF or DOCX file)

**Response:**
```json
{
  "document_id": "uuid-string",
  "filename": "resume.pdf",
  "status": "success",
  "extracted_data": {
    "contact_info": {...},
    "professional_summary": "...",
    "work_experience": [...],
    "education": [...],
    "skills": {...},
    "certifications": [...]
  }
}
```

### GET /api/resume/{document_id}

Retrieve previously extracted resume data.

**Request:**
- Method: GET
- Path Parameter: `document_id` (UUID)

**Response:**
```json
{
  "document_id": "uuid-string",
  "filename": "resume.pdf",
  "extracted_data": {...},
  "created_at": "2025-12-05T10:30:00Z"
}
```

## Usage Examples

### Using cURL

```bash
# Upload a resume
curl -X POST "http://localhost:8000/api/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@resume.pdf"

# Retrieve extracted data
curl -X GET "http://localhost:8000/api/resume/{document_id}" \
  -H "accept: application/json"
```

### Using Python requests

```python
import requests

# Upload resume
with open('resume.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/upload',
        files={'file': f}
    )
    data = response.json()
    document_id = data['document_id']

# Retrieve data
response = requests.get(f'http://localhost:8000/api/resume/{document_id}')
resume_data = response.json()
```

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Invalid file format or missing file
- `404 Not Found`: Document ID not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error during processing

## Logging

The application uses structured logging with Loguru. Logs are written to:
- Console (stdout) with colored output
- `logs/app.log` file with rotation

## LLM Providers

### OpenAI (Recommended for best results)
```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-3.5-turbo  # or gpt-4 for better accuracy
OPENAI_API_KEY=your_key_here
```

### Anthropic Claude
```env
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-sonnet-20240229
ANTHROPIC_API_KEY=your_key_here
```

### Ollama (Local, no API key needed)
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama2  # or mistral, codellama, etc.
```

Make sure Ollama is installed and running: `ollama serve`

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black app/ ui/
```

### Type Checking
```bash
mypy app/
```

## Troubleshooting

### Issue: "API key not found"
- Make sure you've created the `.env` file and added your API key
- Verify the environment variable names match your LLM provider

### Issue: "File upload fails"
- Check that the file is PDF or DOCX format
- Ensure the file size is reasonable (< 10MB)

### Issue: "Ollama connection error"
- Make sure Ollama is installed: `brew install ollama`
- Start Ollama service: `ollama serve`
- Pull the model: `ollama pull llama2`

## License

MIT License

## Author

Built as a take-home assignment for resume parsing with LLM integration.
