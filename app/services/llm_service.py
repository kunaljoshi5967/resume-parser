"""
LLM service for resume parsing using various LLM providers.
"""
import os
import json
import re
import time
from typing import Dict, Any, Optional

import httpx
import openai
from dotenv import load_dotenv

# Try to import json-repair, but make it optional
try:
    from json_repair import loads as json_repair_loads
    HAS_JSON_REPAIR = True
except ImportError:
    HAS_JSON_REPAIR = False
    def json_repair_loads(s):
        """Fallback if json-repair not available"""
        return json.loads(s)

from app.utils.logger import log

# Load environment variables
load_dotenv()


class LLMService:
    """Service for interacting with LLM providers."""
    
    def __init__(self):
        """Initialize LLM service with configuration from environment."""
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()
        self.model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        self._client = None
        
        log.info(f"Initializing LLM service with provider: {self.provider}, model: {self.model}")
        
    def _get_client(self):
        """Get or create LLM client based on provider."""
        if self._client is not None:
            return self._client
            
        if self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment variables")
            self._client = openai.OpenAI(api_key=api_key)
            
        elif self.provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
            self._client = httpx.Client(timeout=120.0)
            self.gemini_api_key = api_key
            
        elif self.provider == "ollama":
            self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
            self._client = httpx.Client(timeout=60.0)
            
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}. Supported: openai, gemini, ollama")
            
        return self._client
    
    def extract_resume_data(self, resume_text: str) -> Dict[str, Any]:
        """
        Extract structured data from resume text using LLM.
        
        Args:
            resume_text: Raw text extracted from resume
            
        Returns:
            Structured dictionary with extracted resume data
        """
        log.info(f"Extracting resume data using {self.provider} ({self.model})")
        
        prompt = self._build_extraction_prompt(resume_text)
        
        try:
            if self.provider == "openai":
                response = self._call_openai(prompt)
            elif self.provider == "gemini":
                response = self._call_gemini(prompt)
            elif self.provider == "ollama":
                response = self._call_ollama(prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
            
            # Parse JSON response
            extracted_data = self._parse_response(response)
            log.info("Successfully extracted resume data")
            return extracted_data
            
        except Exception as e:
            log.error(f"Error extracting resume data: {str(e)}")
            raise
    
    def _build_extraction_prompt(self, resume_text: str) -> str:
        """Build prompt for resume extraction."""
        return f"""Extract resume data as JSON:

{{
  "contact_info": {{"name": "str|null", "email": "str|null", "phone": "str|null", "location": "str|null", "linkedin": "str|null", "github": "str|null", "website": "str|null"}},
  "professional_summary": "str|null",
  "work_experience": [{{"company": "str|null", "role": "str|null", "duration": "str|null", "start_date": "str|null", "end_date": "str|null", "responsibilities": ["str"], "location": "str|null"}}],
  "education": [{{"degree": "str|null", "field_of_study": "str|null", "institution": "str|null", "year": "str|null", "gpa": "str|null", "location": "str|null"}}],
  "skills": {{"technical": ["str"], "soft": ["str"], "languages": ["str"], "frameworks": ["str"], "tools": ["str"], "other": ["str"]}},
  "certifications": [{{"name": "str", "issuer": "str|null", "date": "str|null", "expiry": "str|null", "credential_id": "str|null"}}],
  "projects": [{{"name": "str", "description": "str", "technologies": ["str"], "url": "str|null"}}],
  "awards": ["str"],
  "languages_spoken": ["str"]
}}

Resume: {resume_text}"""
    
    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API."""
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert resume parser. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=4000
        )
        return response.choices[0].message.content
    
    def _call_gemini(self, prompt: str) -> str:
        """Call Google Gemini API via REST."""
        client = self._get_client()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.gemini_api_key}"
        
        payload = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 8000,
                "responseMimeType": "application/json"
            }
        }
        
        # Retry logic for 503, 429, and 500 errors
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                
                # Log full result for debugging
                log.debug(f"Gemini API result: {result}")
                
                # Check for safety filters or prompt feedback
                if "promptFeedback" in result:
                    feedback = result["promptFeedback"]
                    log.warning(f"Gemini prompt feedback: {feedback}")
                    if feedback.get("blockReason"):
                        raise ValueError(f"Gemini blocked request: {feedback.get('blockReason')} - {feedback}")
                
                # Extract text from response
                if "candidates" in result and len(result["candidates"]) > 0:
                    candidate = result["candidates"][0]
                    
                    # Check if candidate was blocked
                    if "finishReason" in candidate:
                        finish_reason = candidate["finishReason"]
                        if finish_reason == "MAX_TOKENS":
                            log.warning(f"Gemini hit token limit. Prompt tokens: {result.get('usageMetadata', {}).get('promptTokenCount', 'unknown')}")
                            raise ValueError(f"Gemini response truncated due to MAX_TOKENS. Try reducing resume text length or increasing maxOutputTokens.")
                        elif finish_reason in ["SAFETY", "RECITATION"]:
                            log.warning(f"Gemini candidate blocked: {finish_reason} - {candidate}")
                            raise ValueError(f"Gemini blocked response: {finish_reason}")
                    
                    if "content" in candidate and "parts" in candidate["content"]:
                        parts = candidate["content"]["parts"]
                        if len(parts) > 0 and "text" in parts[0]:
                            return parts[0]["text"]
                
                # If we get here, no valid content was found
                log.error(f"No valid content in Gemini response: {result}")
                raise ValueError(f"No valid response from Gemini API. Full response: {result}")
                
            except Exception as e:
                error_str = str(e)
                if any(code in error_str for code in ["503", "429", "500", "Service Unavailable", "Too Many Requests"]):
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 2  # 2, 4, 6 seconds
                        log.warning(f"Gemini API returned {error_str}, retrying in {wait_time} seconds... (attempt {attempt + 1}/{max_retries})")
                        time.sleep(wait_time)
                        continue
                raise
    
    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama local API."""
        client = self._get_client()
        response = client.post(
            f"{self.ollama_host}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.1
            }
        )
        response.raise_for_status()
        return response.json()["response"]
    
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM response to extract JSON.
        
        Args:
            response: Raw LLM response
            
        Returns:
            Parsed JSON dictionary
        """
        # Try to extract JSON from response
        response = response.strip()
        
        # Remove markdown code blocks if present
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        
        if response.endswith("```"):
            response = response[:-3]
        
        response = response.strip()
        
        # Find JSON object
        start_idx = response.find("{")
        end_idx = response.rfind("}") + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = response[start_idx:end_idx]
            
            # Try to parse directly first
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                log.warning(f"Initial JSON parse failed at position {e.pos}: {e}. Attempting fixes...")
                
                # Apply aggressive fixes
                # Log the problematic section for debugging
                log.debug(f"Problematic JSON section: {json_str[max(0, e.pos-100):min(len(json_str), e.pos+100)]}")
                
                # Remove trailing commas before closing braces/brackets
                json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
                
                # Remove comments
                json_str = re.sub(r'//.*?\n', '\n', json_str)
                json_str = re.sub(r'/\*.*?\*/', '', json_str, flags=re.DOTALL)
                
                # Fix unquoted property names (common issue)
                # Pattern: word: -> "word":
                json_str = re.sub(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'"\1":', json_str)
                
                # Fix single quotes to double quotes
                json_str = re.sub(r"'([^']*)'", r'"\1"', json_str)
                
                # Fix missing commas between null/boolean and next key
                # Pattern: null\n    "key" -> null,\n    "key"
                json_str = re.sub(r'(null|true|false)\s*\n\s*"', r'\1,\n    "', json_str)
                
                # Fix missing commas between string value and next key (common Gemini issue)
                # Pattern: "value"\n    "key" -> "value",\n    "key"
                json_str = re.sub(r'"\s*\n\s*"', '",\n    "', json_str)
                
                # Fix missing commas between closing brace and next key
                # Pattern: }\n    "key" -> },\n    "key"
                json_str = re.sub(r'}\s*\n\s*"', '},\n    "', json_str)
                
                # Fix missing commas between closing bracket and next key
                # Pattern: ]\n    "key" -> ],\n    "key"
                json_str = re.sub(r']\s*\n\s*"', '],\n    "', json_str)
                
                # Fix missing commas between number and next key
                # Pattern: 123\n    "key" -> 123,\n    "key"
                json_str = re.sub(r'(\d)\s*\n\s*"', r'\1,\n    "', json_str)
                
                # Generic fix: insert missing comma between any value terminator and next key
                # Pattern: ("|}|]|number|null|true|false)\n    "key" -> same with comma
                json_str = re.sub(r'("|}|]|\bnull\b|\btrue\b|\bfalse\b|\d)\s*\n\s*"', r'\1,\n    "', json_str)
                
                # Fix missing quotes around property names that might have been missed
                # Look for patterns like: word\s*: (but not already quoted)
                json_str = re.sub(r'(?<!")([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'"\1":', json_str)
                
                # Fix broken array/object structures
                # Remove extra commas before closing brackets/braces
                json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
                
                # Ultra-aggressive: fix any remaining missing commas by looking for
                # patterns where a closing quote/brace/bracket is followed by a key on new line
                # This handles cases where descriptions or long text ended without proper comma
                json_str = re.sub(r'(["\d}])\s*\n\s*"([a-zA-Z_])', r'\1,\n    "\2', json_str)
                
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError as e2:
                    log.warning(f"Regex fixes didn't work. Trying json-repair at position {e2.pos}: {e2}")
                    
                    try:
                        # Last resort: use json-repair library
                        log.info(f"Using json-repair to fix malformed JSON... (HAS_JSON_REPAIR={HAS_JSON_REPAIR})")
                        repaired = json_repair_loads(json_str)
                        log.info("Successfully repaired JSON using json-repair")
                        return repaired
                    except Exception as e3:
                        log.error(f"json-repair also failed: {e3}")
                        log.error(f"JSON string around error position {e2.pos}: {json_str[max(0, e2.pos-150):min(len(json_str), e2.pos+150)]}")
                        
                        # Save failed JSON for debugging
                        try:
                            import os as os_module
                            log_dir = os_module.path.dirname(os_module.path.abspath(__file__))
                            log_dir = os_module.path.join(log_dir, '..', '..', 'logs')
                            os_module.makedirs(log_dir, exist_ok=True)
                            failed_json_file = os_module.path.join(log_dir, 'failed_json.log')
                            with open(failed_json_file, 'a') as f:
                                f.write(f"\n\n=== Failed JSON at {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
                                f.write(json_str)
                            log.info(f"Failed JSON saved to {failed_json_file}")
                        except Exception as save_error:
                            log.error(f"Failed to save debug JSON: {save_error}")
                        
                        raise ValueError(f"Failed to parse LLM response as JSON: {e2}")
        
        raise ValueError("No valid JSON found in LLM response")
