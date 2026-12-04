import os
import google.generativeai as genai
from django.conf import settings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure the API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def analyze_symptoms_with_llm(symptoms, duration, severity, additional_notes=""):
    """
    Takes patient symptoms and context, constructs a prompt, and queries the Gemini LLM.
    Returns the raw markdown text response.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return ("**Error:** GEMINI_API_KEY is missing or invalid. Please configure your `.env` file.\n\n"
                "To get an API key, visit Google AI Studio.")

    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
You are 'MediSense Smart AI Symptom Analyzer', a helpful medical information AI agent.

IMPORTANT RULES:
1. You MUST NOT claim to provide a definitive medical diagnosis or prescribe treatment.
2. State clearly that you are an AI agent and cannot replace a real doctor.
3. Format your response clearly using Markdown headings and bullet points (avoid raw LaTeX/dollar-sign math).

Patient Input:
- Symptoms: {symptoms}
- Duration: {duration}
- Severity: {severity}
- Additional Notes: {additional_notes if additional_notes else "None provided."}

Please output your analysis using these exact Markdown headings:

### Possible Conditions
(List 2-4 possible conditions based on the symptoms)
- Condition 1
- Condition 2

### Confidence
(State exactly one: Low / Medium / High, based on the specificity of the symptoms)

### Reasoning
(Provide a brief, 2-3 sentence clinical reasoning explaining why these conditions are suspected based on the provided symptoms, duration, and severity.)

### Recommendations & Next Steps
(List 3 actionable, non-prescriptive next steps, such as resting, hydration, or scheduling a doctor's appointment.)

### Emergency Warning Signs
(List 2-3 severe symptoms that would require immediate emergency medical attention given the context.)
"""

        response = model.generate_content(prompt)
        opening_disclaimer = (
            "> **MediSense AI Notice:** I am an AI health agent, not a real doctor. "
            "Because medical decisions are sensitive, please treat this as preliminary guidance "
            "and consult a qualified healthcare professional.\n\n"
        )
        closing_reminder = (
            "\n\n---\n"
            "> **Consult a Real Doctor:** I am an AI assistant and cannot replace clinical examination. "
            "Please consult a licensed doctor for an accurate diagnosis and safe treatment plan."
        )
        text = (response.text or "").strip()
        return opening_disclaimer + text + closing_reminder
        
    except Exception as e:
        return f"**Error during analysis:** {str(e)}\n\nPlease ensure your API key is valid and you have internet connectivity."
