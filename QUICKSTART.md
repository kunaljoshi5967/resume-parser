# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install required packages
pip install -r requirements.txt
```

### Step 2: Configure API Key

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# nano .env
```

Add your API key to `.env`:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key-here
LLM_MODEL=gpt-3.5-turbo
```

### Step 3: Start the Backend

```bash
# Option 1: Use the startup script
./start_api.sh

# Option 2: Run directly
uvicorn app.main:app --reload --port 8000
```

The API will be available at: http://localhost:8000  
API Documentation: http://localhost:8000/docs

### Step 4: Start the UI (in a new terminal)

```bash
# Activate virtual environment
source venv/bin/activate

# Option 1: Use the startup script
./start_ui.sh

# Option 2: Run directly
streamlit run ui/streamlit_app.py
```

The UI will be available at: http://localhost:8501

### Step 5: Upload a Resume!

1. Go to http://localhost:8501
2. Upload a PDF or DOCX resume
3. Click "Extract Information"
4. View the extracted data!

---

## 🧪 Test the API

### Using the Test Script

```bash
python test_api.py path/to/your/resume.pdf
```

### Using cURL

```bash
# Upload resume
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@resume.pdf"

# Get resume (replace with your document_id)
curl -X GET "http://localhost:8000/api/resume/{document_id}"
```

### Using the Interactive API Docs

Visit http://localhost:8000/docs and try the endpoints interactively!

---

## 🔧 Troubleshooting

### "API key not found"
- Make sure you created `.env` file
- Verify your API key is correct
- Restart the backend after changing `.env`

### "Could not connect to API"
- Make sure the backend is running on port 8000
- Check if another application is using port 8000

### "Import errors"
- Make sure you activated the virtual environment: `source venv/bin/activate`
- Try reinstalling: `pip install -r requirements.txt`

---

## 📚 Using Different LLM Providers

### OpenAI (Recommended)
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key
LLM_MODEL=gpt-3.5-turbo
```

### Anthropic Claude
```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-key
LLM_MODEL=claude-3-sonnet-20240229
```

### Ollama (Local, Free!)
```bash
# Install Ollama
brew install ollama  # macOS

# Start Ollama
ollama serve

# Pull a model
ollama pull llama2

# Configure .env
LLM_PROVIDER=ollama
LLM_MODEL=llama2
```

---

## 📖 API Endpoints

### POST /api/upload
Upload and process a resume file.

**Example:**
```python
import requests

with open('resume.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/upload',
        files={'file': f}
    )
    data = response.json()
    print(data['document_id'])
```

### GET /api/resume/{document_id}
Retrieve previously processed resume data.

**Example:**
```python
import requests

response = requests.get(
    f'http://localhost:8000/api/resume/{document_id}'
)
data = response.json()
```

---

## 🎯 What Gets Extracted

- ✅ Contact Information (name, email, phone, location, LinkedIn, GitHub)
- ✅ Professional Summary
- ✅ Work Experience (company, role, duration, responsibilities)
- ✅ Education (degree, institution, year, GPA)
- ✅ Skills (technical, soft, languages, frameworks, tools)
- ✅ Certifications
- ✅ Projects
- ✅ Awards and Honors
- ✅ Languages Spoken

---

## 💡 Tips

1. **Better Results**: Use GPT-4 instead of GPT-3.5 for more accurate extraction
2. **Cost Savings**: Use Ollama with llama2 for free local processing
3. **Large Files**: Increase timeout in `ui/streamlit_app.py` if processing very long resumes
4. **Production**: Replace in-memory storage with a real database (PostgreSQL, MongoDB, etc.)

---

## 🌟 Next Steps

- Try different resume formats
- Test with resumes in different layouts
- Explore the API documentation at http://localhost:8000/docs
- Customize the extraction prompt in `app/services/llm_service.py`
- Add database persistence
- Deploy to production

Enjoy! 🚀
