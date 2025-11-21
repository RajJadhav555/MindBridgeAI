CRISIS_RESOURCES = {
    "immediate_help": [
        {
            "name": "National Suicide Prevention Lifeline (US)",
            "contact": "988",
            "description": "24/7 crisis support for suicide prevention",
            "method": "Call or Text"
        },
        {
            "name": "Crisis Text Line",
            "contact": "Text HOME to 741741",
            "description": "24/7 text-based crisis support",
            "method": "Text"
        },
        {
            "name": "Emergency Services",
            "contact": "911",
            "description": "For immediate life-threatening emergencies",
            "method": "Call"
        }
    ],
    "mental_health_support": [
        {
            "name": "SAMHSA National Helpline",
            "contact": "1-800-662-4357",
            "description": "Substance abuse and mental health services",
            "method": "Call"
        },
        {
            "name": "NAMI Helpline",
            "contact": "1-800-950-6264",
            "description": "National Alliance on Mental Illness support",
            "method": "Call or Text"
        },
        {
            "name": "Disaster Distress Helpline",
            "contact": "1-800-985-5990",
            "description": "For emotional distress related to disasters",
            "method": "Call or Text"
        }
    ],
    "online_resources": [
        {
            "name": "NAMI",
            "url": "https://www.nami.org",
            "description": "Mental health education and support"
        },
        {
            "name": "Mental Health America",
            "url": "https://www.mhanational.org",
            "description": "Screening tools and resources"
        },
        {
            "name": "Anxiety and Depression Association",
            "url": "https://adaa.org",
            "description": "Information on anxiety and depression"
        }
    ]
}

def get_crisis_message() -> str:
    """Returns crisis intervention message for high-risk situations."""
    return """
    🚨 **IMMEDIATE SUPPORT NEEDED** 🚨
    
    Your responses indicate you may be in crisis. Please reach out for immediate support:
    
    **If you're in immediate danger:**
    - Call 911 (Emergency Services)
    - Go to your nearest emergency room
    
    **24/7 Crisis Support:**
    - Call or Text 988 (National Suicide Prevention Lifeline)
    - Text HOME to 741741 (Crisis Text Line)
    
    You don't have to face this alone. Help is available right now.
    """

def get_high_priority_message() -> str:
    """Returns message for high-priority referrals."""
    return """
    ⚠️ **URGENT REFERRAL RECOMMENDED** ⚠️
    
    Based on your assessment, it's important to connect with a mental health professional soon.
    Please schedule an appointment within 24-48 hours.
    
    In the meantime, you can access support through:
    - SAMHSA National Helpline: 1-800-662-4357
    - NAMI Helpline: 1-800-950-6264
    """
