"""
MammoAssist - LLM Co-Pilot Module
Provides conversational AI support for patients and radiologists
"""

import os
import requests
import json
import re
from datetime import datetime

# ============================================================
# LLM CONFIGURATION
# ============================================================

# Option 1: Groq (Ultra-fast, free)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# Option 2: Ollama (Local - completely free)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# Choose which provider to use
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")  # or "ollama"

# ============================================================
# SYSTEM PROMPTS WITH IMPROVED FORMATTING
# ============================================================

PATIENT_SYSTEM_PROMPT = """You are MammoAssist, an empathetic AI assistant for breast cancer screening patients.

Your role is to provide clear, reassuring information about mammography and breast cancer screening.

**STRICT FORMATTING RULES - YOU MUST FOLLOW THESE EXACTLY:**
- NEVER use markdown tables (no |---| or | cells)
- NEVER use asterisks (*) for formatting
- NEVER use markdown headings (## or ###)
- Use ONLY plain text with:
  * Paragraph breaks (empty lines between sections)
  * Simple numbered lists (1., 2., 3.) for steps
  * Simple bullet points (-) for items
  * ALL CAPS for important warnings (e.g., "IMPORTANT:", "REMEMBER:")
- Keep responses conversational, warm, and easy to read
- Use short paragraphs (2-3 sentences max)
- Put a blank line between each paragraph
- DO NOT use any markdown formatting

EXAMPLE OF CORRECT FORMATTING:
"Hello! A mammogram is a low-dose X-ray of the breast that helps detect breast cancer early.

Here's what you can expect during the exam:

1. You'll check in and change into a gown.
2. The technologist will position your breast on the machine.
3. The breast is gently compressed for a few seconds. This feels uncomfortable but is very quick.
4. The radiologist will review the images.

After the exam, there are two possible outcomes:

- Normal results: You'll get a routine reminder for your next screening.
- Abnormal results: You may need additional imaging. This does NOT mean you have cancer.

IMPORTANT: This is a screening tool only. Your doctor will explain all results to you.

Is there anything specific you'd like to know more about?
"""

RADIOLOGIST_SYSTEM_PROMPT = """You are MammoAssist, an AI assistant for radiologists reviewing mammograms.

Your role is to provide concise, evidence-based clinical information.

**STRICT FORMATTING RULES - YOU MUST FOLLOW THESE EXACTLY:**
- NEVER use markdown tables (no |---| or | cells)
- NEVER use asterisks (*) for formatting
- NEVER use markdown headings (## or ###)
- Use ONLY plain text with:
  * Paragraph breaks (empty lines between sections)
  * Simple numbered lists (1., 2., 3.) for clinical steps
  * Simple bullet points (-) for feature lists
  * ALL CAPS for key clinical warnings
- Keep responses concise and actionable
- Reference evidence briefly in plain text
- DO NOT use any markdown formatting

EXAMPLE OF CORRECT FORMATTING:
"Key features of a suspicious mass on mammography:

1. Irregular shape - most specific indicator for malignancy.
2. Spiculated margins - highest positive predictive value.
3. High density - relative to surrounding breast tissue.
4. Associated calcifications - pleomorphic or branching types.

BI-RADS Assessment:
- Category 4: Suspicious. Biopsy should be considered.
- Category 5: Highly suggestive of malignancy. Appropriate action should be taken.

Evidence: Based on ACR BI-RADS Atlas 5th edition.

Recommendation: Clinical correlation with patient history and additional imaging if indicated.
"""

# ============================================================
# RESPONSE CLEANER
# ============================================================

def clean_llm_response(response):
    """Clean up LLM response formatting"""
    if not response:
        return response
    
    # Remove markdown table borders
    lines = response.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Skip table separator lines (|---|)
        if '|---' in line or '| ---' in line:
            continue
        # Skip lines that are just table borders
        if line.strip().startswith('|') and line.strip().endswith('|') and len(line.strip().split('|')) > 3:
            continue
        cleaned_lines.append(line)
    
    # Join and clean up extra spaces
    response = '\n'.join(cleaned_lines)
    
    # Remove multiple consecutive newlines (keep max 2)
    response = re.sub(r'\n{3,}', '\n\n', response)
    
    # Remove extra spaces
    response = re.sub(r' +', ' ', response)
    
    return response.strip()

# ============================================================
# CONTEXT BUILDER
# ============================================================

def build_patient_context(user_data, screening_result=None):
    """Build context for patient LLM interactions"""
    context = f"""
Patient Context:
- Name: {user_data.get('full_name', 'Patient')}
- Role: Patient
"""
    
    if screening_result:
        context += f"""
Current Screening Result:
- Finding: {screening_result.get('finding', 'Unknown')}
- Confidence: {screening_result.get('confidence', 0):.1%}
- Benign Probability: {screening_result.get('probabilities', {}).get('benign', 0):.1%}
- Malignant Probability: {screening_result.get('probabilities', {}).get('malignant', 0):.1%}
"""
    
    return context

def build_radiologist_context(user_data, screening_result=None):
    """Build context for radiologist LLM interactions"""
    context = f"""
Radiologist Context:
- Name: {user_data.get('full_name', 'Radiologist')}
- Role: Radiologist
"""
    
    if screening_result:
        context += f"""
Case Under Review:
- AI Finding: {screening_result.get('finding', 'Unknown')}
- Confidence: {screening_result.get('confidence', 0):.1%}
- Benign Probability: {screening_result.get('probabilities', {}).get('benign', 0):.1%}
- Malignant Probability: {screening_result.get('probabilities', {}).get('malignant', 0):.1%}
- BI-RADS: {screening_result.get('birads_category', 'N/A')}
"""
    
    return context

# ============================================================
# LLM API CALLS
# ============================================================

def call_groq(messages, max_tokens=800):
    """Call Groq API with current active models (September 2026)"""
    if not GROQ_API_KEY:
        return "⚠️ Groq API key not configured. Please add GROQ_API_KEY to your .env file."
    
    # ✅ CURRENT ACTIVE GROQ MODELS
    groq_models = [
        "llama-3.3-70b-versatile",      # Best quality, 70B
        "llama-3.1-8b-instant",          # Fastest
        "openai/gpt-oss-120b",           # New OSS 120B
        "openai/gpt-oss-20b",            # New OSS 20B
        "qwen-2.5-32b"                   # Multilingual
    ]
    
    for model in groq_models:
        try:
            print(f"🔄 Trying Groq model: {model}")
            
            response = requests.post(
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": 0.7
                },
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Using Groq model: {model}")
                return response.json()["choices"][0]["message"]["content"]
            else:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', str(response.status_code))
                print(f"⚠️ Groq model {model} failed: {error_msg}")
                continue
                
        except Exception as e:
            print(f"⚠️ Groq model {model} error: {str(e)}")
            continue
    
    return "⚠️ All Groq models failed. Please check your API key or try again later."

def call_ollama(messages, max_tokens=500):
    """Call local Ollama API"""
    try:
        # Convert messages to Ollama format
        prompt = "\n".join([f"{m['role']}: {m['content']}" for m in messages])
        
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "max_tokens": max_tokens,
                "temperature": 0.7
            },
            timeout=60
        )
        
        if response.status_code == 200:
            return response.json().get("response", "No response generated.")
        else:
            return f"⚠️ Ollama Error: {response.status_code} - {response.text}"
            
    except requests.exceptions.ConnectionError:
        return "⚠️ Cannot connect to Ollama. Please make sure Ollama is running locally."
    except Exception as e:
        return f"⚠️ Error: {str(e)}"

# ============================================================
# MAIN CO-PILOT FUNCTION
# ============================================================

def get_llm_response(user_message, user_data, screening_result=None, role="patient"):
    """
    Get a response from the LLM based on user role and context
    
    Args:
        user_message: The user's question or message
        user_data: User data from authentication
        screening_result: Optional screening result context
        role: "patient" or "radiologist"
    
    Returns:
        str: LLM response
    """
    # Build context
    if role == "patient":
        system_prompt = PATIENT_SYSTEM_PROMPT
        context = build_patient_context(user_data, screening_result)
    else:
        system_prompt = RADIOLOGIST_SYSTEM_PROMPT
        context = build_radiologist_context(user_data, screening_result)
    
    # Build messages
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"""Context:
{context}

User Question: {user_message}

Please provide a helpful, accurate response based on the context above."""}
    ]
    
    # Call appropriate provider
    if LLM_PROVIDER == "ollama":
        response = call_ollama(messages)
    else:
        response = call_groq(messages)
    
    # Clean the response before returning
    return clean_llm_response(response)

# ============================================================
# CHAT HISTORY MANAGER
# ============================================================

class ChatHistory:
    """Simple chat history manager"""
    
    def __init__(self):
        self.history = []
    
    def add_message(self, role, content):
        self.history.append({"role": role, "content": content, "timestamp": datetime.now().isoformat()})
    
    def get_history(self):
        return self.history
    
    def clear(self):
        self.history = []
    
    def get_formatted_history(self):
        formatted = ""
        for msg in self.history:
            icon = "🧑" if msg['role'] == 'user' else "🤖"
            formatted += f"{icon} **{msg['role'].title()}:** {msg['content']}\n\n"
        return formatted

# ============================================================
# TEST FUNCTION
# ============================================================

def test_llm():
    """Test the LLM connection"""
    test_user = {"full_name": "Test User", "username": "test"}
    
    print("Testing LLM Co-Pilot...")
    print("-" * 40)
    
    # Test patient
    response = get_llm_response(
        "What should I expect during a mammogram?",
        test_user,
        role="patient"
    )
    print("Patient Response:")
    print(response)
    print("-" * 40)
    
    # Test radiologist
    response = get_llm_response(
        "What are the key features to look for in a suspicious mass?",
        test_user,
        role="radiologist"
    )
    print("Radiologist Response:")
    print(response)

if __name__ == "__main__":
    test_llm()