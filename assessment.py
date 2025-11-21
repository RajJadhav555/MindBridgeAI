import pandas as pd
from typing import Dict, List, Tuple

PHQ9_QUESTIONS = [
    "Little interest or pleasure in doing things",
    "Feeling down, depressed, or hopeless",
    "Trouble falling or staying asleep, or sleeping too much",
    "Feeling tired or having little energy",
    "Poor appetite or overeating",
    "Feeling bad about yourself - or that you are a failure or have let yourself or your family down",
    "Trouble concentrating on things, such as reading the newspaper or watching television",
    "Moving or speaking so slowly that other people could have noticed. Or the opposite - being so fidgety or restless that you have been moving around a lot more than usual",
    "Thoughts that you would be better off dead, or of hurting yourself in some way"
]

GAD7_QUESTIONS = [
    "Feeling nervous, anxious, or on edge",
    "Not being able to stop or control worrying",
    "Worrying too much about different things",
    "Trouble relaxing",
    "Being so restless that it is hard to sit still",
    "Becoming easily annoyed or irritable",
    "Feeling afraid, as if something awful might happen"
]

RESPONSE_OPTIONS = {
    0: "Not at all",
    1: "Several days",
    2: "More than half the days",
    3: "Nearly every day"
}

def calculate_phq9_score(responses: List[int]) -> Dict:
    total_score = sum(responses)
    
    if total_score >= 20:
        severity = "Severe"
        recommendation = "Immediate referral to mental health specialist recommended"
        priority = "HIGH"
    elif total_score >= 15:
        severity = "Moderately Severe"
        recommendation = "Prompt referral to mental health professional recommended"
        priority = "HIGH"
    elif total_score >= 10:
        severity = "Moderate"
        recommendation = "Referral to mental health professional recommended within 2 weeks"
        priority = "MEDIUM"
    elif total_score >= 5:
        severity = "Mild"
        recommendation = "Watchful waiting, follow-up in 2-4 weeks, consider self-help resources"
        priority = "LOW"
    else:
        severity = "Minimal/None"
        recommendation = "No treatment needed at this time, maintain healthy lifestyle"
        priority = "LOW"
    
    suicide_risk = responses[8] > 0 if len(responses) >= 9 else False
    
    return {
        "score": total_score,
        "severity": severity,
        "recommendation": recommendation,
        "priority": priority,
        "suicide_risk": suicide_risk,
        "max_score": 27,
        "assessment_type": "PHQ-9 (Depression)"
    }

def calculate_gad7_score(responses: List[int]) -> Dict:
    total_score = sum(responses)
    
    if total_score >= 15:
        severity = "Severe"
        recommendation = "Prompt referral to mental health professional recommended"
        priority = "HIGH"
    elif total_score >= 10:
        severity = "Moderate"
        recommendation = "Referral to mental health professional recommended within 2 weeks"
        priority = "MEDIUM"
    elif total_score >= 5:
        severity = "Mild"
        recommendation = "Watchful waiting, consider self-help resources and relaxation techniques"
        priority = "LOW"
    else:
        severity = "Minimal/None"
        recommendation = "No treatment needed at this time, maintain stress management practices"
        priority = "LOW"
    
    return {
        "score": total_score,
        "severity": severity,
        "recommendation": recommendation,
        "priority": priority,
        "suicide_risk": False,
        "max_score": 21,
        "assessment_type": "GAD-7 (Anxiety)"
    }

def get_combined_risk_level(phq9_result: Dict, gad7_result: Dict) -> str:
    if phq9_result["suicide_risk"]:
        return "CRISIS"
    
    priorities = [phq9_result["priority"], gad7_result["priority"]]
    
    if "HIGH" in priorities:
        return "HIGH"
    elif "MEDIUM" in priorities:
        return "MEDIUM"
    else:
        return "LOW"

def get_triage_category(combined_risk: str, suicide_risk: bool) -> Dict:
    if suicide_risk:
        return {
            "category": "CRISIS - Immediate Intervention Required",
            "action": "Contact crisis services immediately",
            "timeline": "IMMEDIATE",
            "color": "red"
        }
    elif combined_risk == "HIGH":
        return {
            "category": "High Priority - Urgent Referral",
            "action": "Schedule mental health appointment within 24-48 hours",
            "timeline": "24-48 HOURS",
            "color": "orange"
        }
    elif combined_risk == "MEDIUM":
        return {
            "category": "Medium Priority - Standard Referral",
            "action": "Schedule mental health appointment within 1-2 weeks",
            "timeline": "1-2 WEEKS",
            "color": "yellow"
        }
    else:
        return {
            "category": "Low Priority - Monitoring & Self-Help",
            "action": "Self-help resources and follow-up in 2-4 weeks",
            "timeline": "2-4 WEEKS",
            "color": "green"
        }
