from typing import Optional, List
from datetime import datetime
from database import get_db, close_db, Assessment, ChatSession, User, UserRole
from sqlalchemy.orm import Session

def save_assessment(user_id: int, phq9_responses: list, phq9_result: dict, 
                   gad7_responses: list, gad7_result: dict, 
                   combined_risk: str, triage: dict, coping_strategies: list = None) -> Optional[int]:
    """Save assessment to database."""
    db = get_db()
    try:
        assessment = Assessment(
            user_id=user_id,
            phq9_responses=phq9_responses,
            phq9_score=phq9_result["score"],
            phq9_severity=phq9_result["severity"],
            gad7_responses=gad7_responses,
            gad7_score=gad7_result["score"],
            gad7_severity=gad7_result["severity"],
            combined_risk_level=combined_risk,
            triage_category=triage["category"],
            triage_timeline=triage["timeline"],
            suicide_risk_detected=phq9_result["suicide_risk"],
            crisis_intervention_provided=phq9_result["suicide_risk"] or combined_risk == "HIGH",
            coping_strategies=coping_strategies
        )
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        return assessment.id
    except Exception as e:
        db.rollback()
        return None
    finally:
        close_db(db)

def get_user_assessments(user_id: int, limit: int = 10) -> List[Assessment]:
    """Get user's assessment history."""
    db = get_db()
    try:
        return db.query(Assessment).filter(
            Assessment.user_id == user_id
        ).order_by(Assessment.created_at.desc()).limit(limit).all()
    finally:
        close_db(db)

def get_assessment_by_id(assessment_id: int) -> Optional[Assessment]:
    """Get assessment by ID."""
    db = get_db()
    try:
        return db.query(Assessment).filter(Assessment.id == assessment_id).first()
    finally:
        close_db(db)

def save_chat_session(user_id: int, assessment_id: Optional[int], messages: list, 
                     crisis_detected: bool = False) -> Optional[int]:
    """Save or update chat session."""
    db = get_db()
    try:
        chat_session = ChatSession(
            user_id=user_id,
            assessment_id=assessment_id,
            messages=messages,
            crisis_detected=crisis_detected,
            crisis_timestamp=datetime.utcnow() if crisis_detected else None
        )
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)
        return chat_session.id
    except Exception as e:
        db.rollback()
        return None
    finally:
        close_db(db)

def get_high_risk_assessments(days: int = 7, limit: int = 50) -> List[Assessment]:
    """Get high-risk assessments for clinician review."""
    db = get_db()
    try:
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return db.query(Assessment).filter(
            Assessment.created_at >= cutoff_date,
            Assessment.combined_risk_level.in_(["HIGH", "CRISIS"])
        ).order_by(Assessment.created_at.desc()).limit(limit).all()
    finally:
        close_db(db)

def update_clinician_review(assessment_id: int, clinician_id: int, notes: str) -> bool:
    """Update assessment with clinician review. Enforces clinician role authorization."""
    db = get_db()
    try:
        clinician = db.query(User).filter(User.id == clinician_id).first()
        if not clinician or clinician.role != UserRole.CLINICIAN:
            return False
        
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if assessment:
            assessment.reviewed_by_clinician = True
            assessment.reviewed_at = datetime.utcnow()
            assessment.reviewed_by_user_id = clinician_id
            assessment.clinician_notes = notes
            db.commit()
            return True
        return False
    except Exception as e:
        db.rollback()
        return False
    finally:
        close_db(db)
