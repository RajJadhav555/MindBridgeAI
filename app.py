import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from assessment import (
    PHQ9_QUESTIONS, GAD7_QUESTIONS, RESPONSE_OPTIONS,
    calculate_phq9_score, calculate_gad7_score,
    get_combined_risk_level, get_triage_category
)
from ai_support import get_ai_response, analyze_crisis_indicators, get_coping_strategies
from crisis_resources import CRISIS_RESOURCES, get_crisis_message, get_high_priority_message
from auth_pages import render_login, render_register
from db_operations import save_assessment, get_user_assessments, get_high_risk_assessments, update_clinician_review, save_chat_session
from database import UserRole, init_db

init_db()

st.set_page_config(
    page_title="MindBridge - Mental Health Triage",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'page' not in st.session_state:
    st.session_state.page = 'home'
if 'phq9_responses' not in st.session_state:
    st.session_state.phq9_responses = []
if 'gad7_responses' not in st.session_state:
    st.session_state.gad7_responses = []
if 'assessment_complete' not in st.session_state:
    st.session_state.assessment_complete = False
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'phq9_result' not in st.session_state:
    st.session_state.phq9_result = None
if 'gad7_result' not in st.session_state:
    st.session_state.gad7_result = None
if 'current_assessment_id' not in st.session_state:
    st.session_state.current_assessment_id = None

def navigate_to(page):
    st.session_state.page = page
    st.rerun()

def render_sidebar():
    with st.sidebar:
        st.title("🧠 MindBridge")
        st.markdown("*Mental Health Triage & Support*")
        
        if st.session_state.authenticated:
            st.success(f"👤 {st.session_state.username}")
            if st.session_state.user_role == "clinician":
                st.info("🩺 Clinician Account")
        
        st.divider()
        
        if st.button("🏠 Home", use_container_width=True):
            navigate_to('home')
        
        if st.session_state.authenticated:
            if st.button("📋 New Assessment", use_container_width=True):
                navigate_to('assessment')
            
            if st.button("📚 Assessment History", use_container_width=True):
                navigate_to('history')
            
            if st.session_state.user_role == "clinician":
                if st.button("🩺 Clinician Dashboard", use_container_width=True):
                    navigate_to('clinician_dashboard')
        else:
            if st.button("📋 Assessment (Guest)", use_container_width=True):
                navigate_to('assessment')
        
        if st.session_state.assessment_complete:
            if st.button("📊 Results", use_container_width=True):
                navigate_to('results')
            
            if st.button("💬 AI Support Chat", use_container_width=True):
                navigate_to('chat')
        
        if st.button("🆘 Crisis Resources", use_container_width=True):
            navigate_to('crisis')
        
        st.divider()
        
        if st.session_state.authenticated:
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user_id = None
                st.session_state.username = None
                st.session_state.user_role = None
                st.session_state.page = 'home'
                st.rerun()
        else:
            if st.button("🔐 Login / Register", use_container_width=True):
                navigate_to('login')
        
        st.divider()
        st.markdown("""
        ### About MindBridge
        An AI-powered mental health triage system providing:
        - Evidence-based symptom assessment
        - Risk stratification
        - Therapeutic support
        - Crisis intervention resources
        
        **⚠️ Important**: This is not a substitute for professional medical advice.
        """)

def render_home():
    st.title("Welcome to MindBridge 🧠")
    st.markdown("### Real-Time Mental Health Triage and AI-Powered Symptom Management")
    
    st.markdown("""
    MindBridge combines evidence-based clinical assessments with AI-powered therapeutic support 
    to help you understand and manage your mental health symptoms while connecting you with 
    appropriate professional care.
    
    ---
    
    #### How It Works:
    
    1. **📋 Complete Assessment**: Take validated screening questionnaires (PHQ-9 for depression, GAD-7 for anxiety)
    2. **🎯 Get Personalized Triage**: Receive immediate risk assessment and referral recommendations
    3. **💬 Access AI Support**: Chat with our AI assistant for evidence-based coping strategies
    4. **🆘 Crisis Resources**: Access immediate help if you're in crisis
    
    ---
    
    #### What You'll Receive:
    
    ✅ Validated symptom severity scores  
    ✅ Personalized referral recommendations  
    ✅ Evidence-based coping strategies  
    ✅ AI-powered therapeutic support  
    ✅ Crisis intervention resources when needed  
    
    ---
    
    **⚠️ Important Disclaimer**
    
    MindBridge is designed to support, not replace, professional mental health care. If you're experiencing 
    a mental health crisis, please call 988 (Suicide & Crisis Lifeline) or go to your nearest emergency room.
    
    This tool provides preliminary assessment and support while you await or seek professional treatment.
    """)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start Assessment", type="primary", use_container_width=True):
            navigate_to('assessment')

def render_assessment():
    st.session_state.current_assessment_id = None
    st.session_state.assessment_complete = False
    
    st.title("Mental Health Assessment 📋")
    
    st.markdown("""
    This assessment uses two validated screening tools:
    - **PHQ-9**: Patient Health Questionnaire for Depression (9 items)
    - **GAD-7**: Generalized Anxiety Disorder Scale (7 items)
    
    Please answer based on how you've been feeling over the **last 2 weeks**.
    """)
    
    st.divider()
    
    st.subheader("PHQ-9: Depression Screening")
    st.markdown("*Over the last 2 weeks, how often have you been bothered by the following problems?*")
    
    phq9_responses = []
    for i, question in enumerate(PHQ9_QUESTIONS):
        response = st.radio(
            f"{i+1}. {question}",
            options=list(RESPONSE_OPTIONS.keys()),
            format_func=lambda x: RESPONSE_OPTIONS[x],
            key=f"phq9_{i}",
            horizontal=True
        )
        phq9_responses.append(response)
    
    st.divider()
    
    st.subheader("GAD-7: Anxiety Screening")
    st.markdown("*Over the last 2 weeks, how often have you been bothered by the following problems?*")
    
    gad7_responses = []
    for i, question in enumerate(GAD7_QUESTIONS):
        response = st.radio(
            f"{i+1}. {question}",
            options=list(RESPONSE_OPTIONS.keys()),
            format_func=lambda x: RESPONSE_OPTIONS[x],
            key=f"gad7_{i}",
            horizontal=True
        )
        gad7_responses.append(response)
    
    st.divider()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("📊 Submit Assessment", type="primary", use_container_width=True):
            st.session_state.phq9_responses = phq9_responses
            st.session_state.gad7_responses = gad7_responses
            
            st.session_state.phq9_result = calculate_phq9_score(phq9_responses)
            st.session_state.gad7_result = calculate_gad7_score(gad7_responses)
            
            st.session_state.assessment_complete = True
            navigate_to('results')

def render_results():
    if not st.session_state.assessment_complete:
        st.warning("Please complete the assessment first.")
        if st.button("Go to Assessment"):
            navigate_to('assessment')
        return
    
    st.title("Assessment Results 📊")
    
    phq9 = st.session_state.phq9_result
    gad7 = st.session_state.gad7_result
    
    combined_risk = get_combined_risk_level(phq9, gad7)
    triage = get_triage_category(combined_risk, phq9["suicide_risk"])
    
    if phq9["suicide_risk"]:
        st.error(get_crisis_message())
    elif combined_risk == "HIGH":
        st.warning(get_high_priority_message())
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Depression Assessment (PHQ-9)")
        
        fig_phq9 = go.Figure(go.Indicator(
            mode="gauge+number",
            value=phq9["score"],
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': f"Score: {phq9['score']}/{phq9['max_score']}"},
            gauge={
                'axis': {'range': [None, 27]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 5], 'color': "lightgreen"},
                    {'range': [5, 10], 'color': "yellow"},
                    {'range': [10, 15], 'color': "orange"},
                    {'range': [15, 27], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': phq9["score"]
                }
            }
        ))
        fig_phq9.update_layout(height=300)
        st.plotly_chart(fig_phq9, use_container_width=True)
        
        st.metric("Severity Level", phq9["severity"])
        st.info(phq9["recommendation"])
    
    with col2:
        st.subheader("Anxiety Assessment (GAD-7)")
        
        fig_gad7 = go.Figure(go.Indicator(
            mode="gauge+number",
            value=gad7["score"],
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': f"Score: {gad7['score']}/{gad7['max_score']}"},
            gauge={
                'axis': {'range': [None, 21]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 5], 'color': "lightgreen"},
                    {'range': [5, 10], 'color': "yellow"},
                    {'range': [10, 15], 'color': "orange"},
                    {'range': [15, 21], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': gad7["score"]
                }
            }
        ))
        fig_gad7.update_layout(height=300)
        st.plotly_chart(fig_gad7, use_container_width=True)
        
        st.metric("Severity Level", gad7["severity"])
        st.info(gad7["recommendation"])
    
    st.divider()
    
    st.subheader("Overall Triage Assessment")
    
    color_map = {"red": "🔴", "orange": "🟠", "yellow": "🟡", "green": "🟢"}
    st.markdown(f"### {color_map[triage['color']]} {triage['category']}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Priority Level", combined_risk)
    with col2:
        st.metric("Recommended Timeline", triage['timeline'])
    
    st.info(f"**Recommended Action**: {triage['action']}")
    
    st.divider()
    
    st.subheader("Personalized Coping Strategies")
    
    symptom_type = "both"
    if phq9["score"] > gad7["score"] * 1.3:
        symptom_type = "depression"
    elif gad7["score"] > phq9["score"] * 1.3:
        symptom_type = "anxiety"
    
    max_severity = phq9["severity"] if phq9["score"] >= gad7["score"] else gad7["severity"]
    
    with st.spinner("Generating personalized coping strategies..."):
        strategies = get_coping_strategies(symptom_type, max_severity)
    
    for i, strategy in enumerate(strategies, 1):
        st.markdown(f"**{i}.** {strategy}")
    
    if st.session_state.authenticated and st.session_state.current_assessment_id is None:
        assessment_id = save_assessment(
            st.session_state.user_id,
            st.session_state.phq9_responses,
            phq9,
            st.session_state.gad7_responses,
            gad7,
            combined_risk,
            triage,
            strategies
        )
        if assessment_id:
            st.session_state.current_assessment_id = assessment_id
            st.success("✅ Assessment saved to your history!")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💬 Talk to AI Support", type="primary", use_container_width=True):
            navigate_to('chat')
    with col2:
        if st.button("🆘 View Crisis Resources", use_container_width=True):
            navigate_to('crisis')

def render_chat():
    st.title("AI Therapeutic Support 💬")
    
    st.markdown("""
    Chat with our AI assistant for evidence-based coping strategies and emotional support. 
    This is not a replacement for professional therapy, but can provide helpful guidance while 
    you await or seek professional care.
    """)
    
    st.divider()
    
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    user_input = st.chat_input("Share what's on your mind...")
    
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        
        with st.chat_message("user"):
            st.markdown(user_input)
        
        crisis_check = analyze_crisis_indicators(user_input)
        
        if crisis_check.get("crisis_detected") and crisis_check.get("confidence", 0) > 0.7:
            with st.chat_message("assistant"):
                st.error(get_crisis_message())
                st.session_state.chat_history.append({
                    "role": "assistant", 
                    "content": get_crisis_message()
                })
        else:
            with st.spinner("Thinking..."):
                conversation_history = [
                    {"role": msg["role"], "content": msg["content"]} 
                    for msg in st.session_state.chat_history[:-1]
                ]
                
                ai_response = get_ai_response(user_input, conversation_history)
            
            with st.chat_message("assistant"):
                st.markdown(ai_response)
            
            st.session_state.chat_history.append({"role": "assistant", "content": ai_response})
        
        st.rerun()
    
    if st.session_state.chat_history:
        st.divider()
        if st.button("🔄 Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()

def render_crisis():
    st.title("Crisis Resources 🆘")
    
    st.error("""
    ### If you're in immediate danger:
    - Call **911** for emergency services
    - Go to your nearest emergency room
    - Call the **National Suicide Prevention Lifeline: 988**
    """)
    
    st.divider()
    
    st.subheader("24/7 Immediate Help")
    for resource in CRISIS_RESOURCES["immediate_help"]:
        with st.container():
            st.markdown(f"### {resource['name']}")
            st.markdown(f"**Contact**: {resource['contact']}")
            st.markdown(f"**Method**: {resource['method']}")
            st.markdown(f"*{resource['description']}*")
            st.divider()
    
    st.subheader("Mental Health Support Lines")
    for resource in CRISIS_RESOURCES["mental_health_support"]:
        with st.container():
            st.markdown(f"### {resource['name']}")
            st.markdown(f"**Contact**: {resource['contact']}")
            st.markdown(f"**Method**: {resource['method']}")
            st.markdown(f"*{resource['description']}*")
            st.divider()
    
    st.subheader("Online Resources")
    for resource in CRISIS_RESOURCES["online_resources"]:
        st.markdown(f"**[{resource['name']}]({resource['url']})**: {resource['description']}")

def render_history():
    """Render assessment history page."""
    if not st.session_state.authenticated:
        st.warning("Please log in to view your assessment history.")
        return
    
    st.title("Assessment History 📚")
    
    assessments = get_user_assessments(st.session_state.user_id, limit=20)
    
    if not assessments:
        st.info("You haven't completed any assessments yet. Take your first assessment to start tracking your mental health journey!")
        if st.button("📋 Start New Assessment", type="primary"):
            navigate_to('assessment')
        return
    
    st.markdown(f"Showing your last {len(assessments)} assessments")
    
    for assessment in assessments:
        with st.expander(f"📅 {assessment.created_at.strftime('%B %d, %Y at %I:%M %p')} - Risk: {assessment.combined_risk_level}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("PHQ-9 Score", f"{assessment.phq9_score}/27")
                st.caption(f"Severity: {assessment.phq9_severity}")
            with col2:
                st.metric("GAD-7 Score", f"{assessment.gad7_score}/21")
                st.caption(f"Severity: {assessment.gad7_severity}")
            with col3:
                st.metric("Triage", assessment.triage_category)
                st.caption(f"Timeline: {assessment.triage_timeline}")
            
            if assessment.suicide_risk_detected:
                st.error("⚠️ Suicide risk detected in this assessment")
            
            if assessment.reviewed_by_clinician:
                st.success("✅ Reviewed by clinician")
                if assessment.clinician_notes:
                    st.markdown("**Clinician Notes:**")
                    st.info(assessment.clinician_notes)

def render_clinician_dashboard():
    """Render clinician dashboard for reviewing high-risk assessments."""
    if not st.session_state.authenticated or st.session_state.user_role != "clinician":
        st.error("Access denied. Clinician account required.")
        return
    
    st.title("Clinician Dashboard 🩺")
    
    st.markdown("### High-Risk Patient Queue")
    
    assessments = get_high_risk_assessments(days=7, limit=50)
    
    if not assessments:
        st.success("No high-risk assessments requiring review in the past 7 days.")
        return
    
    st.warning(f"**{len(assessments)} high-risk assessments** requiring attention")
    
    for assessment in assessments:
        status_color = "🔴" if assessment.combined_risk_level == "CRISIS" else "🟠"
        reviewed_status = "✅" if assessment.reviewed_by_clinician else "⏳ Pending Review"
        
        with st.expander(f"{status_color} Patient #{assessment.user_id} - {assessment.created_at.strftime('%B %d, %Y')} - {reviewed_status}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("PHQ-9", f"{assessment.phq9_score}/27", assessment.phq9_severity)
            with col2:
                st.metric("GAD-7", f"{assessment.gad7_score}/21", assessment.gad7_severity)
            with col3:
                st.metric("Risk Level", assessment.combined_risk_level)
            
            if assessment.suicide_risk_detected:
                st.error("🚨 **SUICIDE RISK DETECTED**")
            
            st.markdown("**Triage Category:**")
            st.info(f"{assessment.triage_category} - {assessment.triage_timeline}")
            
            if assessment.reviewed_by_clinician:
                st.success("**Status:** Reviewed")
                if assessment.clinician_notes:
                    st.markdown("**Clinician Notes:**")
                    st.text_area("Notes", value=assessment.clinician_notes, disabled=True, key=f"notes_view_{assessment.id}")
            else:
                st.warning("**Status:** Pending Review")
                
                with st.form(f"review_form_{assessment.id}"):
                    notes = st.text_area("Clinical Notes", key=f"notes_{assessment.id}")
                    if st.form_submit_button("✅ Mark as Reviewed"):
                        if update_clinician_review(assessment.id, st.session_state.user_id, notes):
                            st.success("Assessment marked as reviewed!")
                            st.rerun()
                        else:
                            st.error("Failed to update review status.")

def main():
    render_sidebar()
    
    if st.session_state.page == 'login':
        render_login()
    elif st.session_state.page == 'register':
        render_register()
    elif st.session_state.page == 'home':
        render_home()
    elif st.session_state.page == 'assessment':
        render_assessment()
    elif st.session_state.page == 'results':
        render_results()
    elif st.session_state.page == 'chat':
        render_chat()
    elif st.session_state.page == 'crisis':
        render_crisis()
    elif st.session_state.page == 'history':
        render_history()
    elif st.session_state.page == 'clinician_dashboard':
        render_clinician_dashboard()

if __name__ == "__main__":
    main()
