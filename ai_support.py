import os
import json
from typing import Optional, List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
openai_client = OpenAI(api_key=OPENAI_API_KEY)

THERAPEUTIC_SYSTEM_PROMPT = """You are a compassionate and evidence-based mental health support assistant. Your role is to:

1. Provide empathetic, non-judgmental support to individuals experiencing anxiety and depression
2. Offer evidence-based coping strategies from CBT (Cognitive Behavioral Therapy), mindfulness, and other therapeutic approaches
3. Provide psychoeducation about mental health symptoms and self-care
4. Encourage healthy behaviors and positive coping mechanisms
5. NEVER diagnose, prescribe medication, or replace professional mental health care
6. Always encourage seeking professional help when appropriate
7. Be alert to crisis situations and direct to emergency services if needed

Guidelines:
- Use warm, supportive language
- Validate feelings while offering hope
- Provide practical, actionable coping strategies
- Keep responses concise (2-3 paragraphs maximum)
- If detecting crisis language (suicide, self-harm), immediately recommend crisis resources
- Avoid giving specific medical advice or diagnoses
- Focus on empowerment and resilience-building

Remember: You are a supportive tool, not a replacement for professional mental health care."""

def get_ai_response(user_message: str, conversation_history: Optional[List[Dict[str, str]]] = None) -> str:
    """
    Get AI-powered therapeutic support response using OpenAI GPT-5.
    
    Args:
        user_message: The user's current message
        conversation_history: List of previous messages in format [{"role": "user/assistant", "content": "..."}]
    
    Returns:
        AI-generated supportive response
    """
    try:
        messages = [{"role": "system", "content": THERAPEUTIC_SYSTEM_PROMPT}]
        
        if conversation_history:
            messages.extend(conversation_history)
        
        messages.append({"role": "user", "content": user_message})
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = openai_client.chat.completions.create(
            model="gpt-5",
            messages=messages,
            max_completion_tokens=500
        )
        
        return response.choices[0].message.content or ""
        
    except Exception as e:
        return f"I apologize, but I'm having trouble connecting right now. Please try again or contact support if this continues. Error: {str(e)}"

def analyze_crisis_indicators(text: str) -> Dict[str, Any]:
    """
    Analyze text for crisis indicators using AI.
    
    Returns:
        Dictionary with crisis_detected (bool) and confidence (float)
    """
    try:
        crisis_prompt = f"""Analyze the following text for mental health crisis indicators such as:
- Suicidal ideation or intent
- Self-harm thoughts or plans
- Immediate danger to self or others
- Severe distress requiring immediate intervention

Text: "{text}"

Respond with JSON only: {{"crisis_detected": true/false, "confidence": 0.0-1.0, "reason": "brief explanation"}}"""

        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = openai_client.chat.completions.create(
            model="gpt-5",
            messages=[{"role": "user", "content": crisis_prompt}],
            response_format={"type": "json_object"},
            max_completion_tokens=150
        )
        
        content = response.choices[0].message.content or "{}"
        result = json.loads(content)
        return result
        
    except Exception as e:
        return {"crisis_detected": False, "confidence": 0.0, "reason": f"Error: {str(e)}"}

def get_coping_strategies(symptom_type: str, severity: str) -> List[str]:
    """
    Get personalized coping strategies based on symptoms and severity.
    
    Args:
        symptom_type: "anxiety", "depression", or "both"
        severity: "Mild", "Moderate", "Moderately Severe", or "Severe"
    
    Returns:
        List of coping strategy recommendations
    """
    try:
        prompt = f"""Provide 5 evidence-based coping strategies for someone experiencing {severity.lower()} {symptom_type}. 
        
Format as a JSON array of strings, each strategy should be:
- Specific and actionable
- Evidence-based (CBT, mindfulness, behavioral activation)
- Appropriate for the severity level
- Concise (1-2 sentences)

Example format: {{"strategies": ["Strategy 1", "Strategy 2", ...]}}"""

        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = openai_client.chat.completions.create(
            model="gpt-5",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            max_completion_tokens=400
        )
        
        content = response.choices[0].message.content or "{}"
        result = json.loads(content)
        return result.get("strategies", [])
        
    except Exception as e:
        return [
            "Practice deep breathing: Breathe in for 4 counts, hold for 4, exhale for 4",
            "Engage in physical activity: Even a 10-minute walk can improve mood",
            "Reach out to a trusted friend or family member for support",
            "Practice self-compassion: Treat yourself with the same kindness you'd show a friend",
            "Establish a daily routine with regular sleep, meals, and activities"
        ]
