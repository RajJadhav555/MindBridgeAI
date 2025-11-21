# MindBridge: Mental Health Triage System

## Overview

MindBridge is a real-time mental health triage and AI-powered symptom management system built with Python and Streamlit. The application provides evidence-based clinical assessments using validated screening tools (PHQ-9 for depression, GAD-7 for anxiety), automated risk stratification, and AI-powered therapeutic support through OpenAI's GPT-5 model. The system is designed to reduce clinician assessment time while providing immediate, compassionate support to individuals experiencing mental health challenges, with built-in crisis detection and resource provision capabilities.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Web Framework**: Streamlit-based single-page application with multi-view navigation
- **Decision**: Streamlit provides rapid prototyping for data-driven healthcare applications with built-in state management
- **Rationale**: Enables quick development of interactive forms, visualizations, and chat interfaces without complex frontend frameworks
- **State Management**: Session-based state tracking for assessment responses, chat history, and navigation using `st.session_state`

**Multi-Page Navigation**: Custom page routing system using session state
- **Decision**: Implemented custom navigation rather than Streamlit's native multi-page apps
- **Rationale**: Provides finer control over state preservation across views (home, assessment, results, AI chat)
- **Pages**: Home (landing), Assessment (questionnaires), Results (triage recommendations), AI Support (therapeutic chatbot)

**Data Visualization**: Plotly for interactive assessment result charts
- **Decision**: Plotly integration for clinical score visualization
- **Rationale**: Provides professional, interactive graphs suitable for healthcare dashboards

### Backend Architecture

**Clinical Assessment Engine** (`assessment.py`)
- **Validated Instruments**: PHQ-9 (9-item depression screener) and GAD-7 (7-item anxiety screener)
- **Scoring Algorithm**: Evidence-based severity classification with threshold-based risk stratification
- **Triage Logic**: Multi-level priority system (HIGH/MEDIUM/LOW) based on combined depression and anxiety scores
- **Decision Trees**: Clinical decision support for referral recommendations and treatment urgency

**AI Therapeutic Support** (`ai_support.py`)
- **Model**: OpenAI GPT-5 (released August 7, 2025)
- **System Prompt**: Carefully crafted prompt enforcing evidence-based therapeutic boundaries, CBT/mindfulness approaches, and crisis detection
- **Conversation Management**: Stateful chat history tracking for contextual responses
- **Safety Mechanisms**: 
  - Crisis language detection for suicide/self-harm indicators
  - Hard boundaries against diagnosis and medication advice
  - Automatic crisis resource referrals

**Crisis Detection & Resources** (`crisis_resources.py`)
- **Resource Database**: Structured collection of crisis hotlines, mental health services, and online resources
- **Categorization**: Immediate help (988, Crisis Text Line, 911), ongoing mental health support (SAMHSA, NAMI), and online resources
- **Auto-Triggered Messaging**: Context-aware crisis intervention based on assessment severity and AI conversation analysis

### Application Flow

1. **User Journey**: Home → Assessment → Results/Triage → AI Support (optional)
2. **Assessment Flow**: Sequential presentation of PHQ-9 followed by GAD-7 questions with 4-point Likert scale responses
3. **Risk Calculation**: Combined severity analysis triggers triage category and generates clinical recommendations
4. **AI Integration**: Post-assessment therapeutic chat with conversation history and crisis monitoring
5. **State Persistence**: All assessment data and chat history maintained in session for cross-page functionality

### Design Patterns

**Separation of Concerns**: Clear module boundaries
- `assessment.py`: Clinical logic and scoring
- `ai_support.py`: AI interaction layer
- `crisis_resources.py`: Static resource data
- `app.py`: Presentation and orchestration

**Configuration Over Code**: Questions, response options, and thresholds defined as data structures rather than hardcoded logic

**Fail-Safe Design**: Multiple safety layers for crisis situations including automatic detection, resource provision, and professional referral messaging

## External Dependencies

### Third-Party APIs

**OpenAI GPT-5 API**
- **Purpose**: Powers therapeutic chatbot with natural language understanding and evidence-based mental health support
- **Authentication**: API key via environment variable `OPENAI_API_KEY`
- **Model**: `gpt-5` (latest model as of August 2025)
- **Integration**: Python `openai` client library
- **Usage**: Chat completions with system prompt for therapeutic boundaries and conversation history

### Python Packages

**Core Framework**
- `streamlit`: Web application framework for interactive UI and state management

**Data Processing & Visualization**
- `pandas`: Data manipulation for assessment results
- `plotly`: Interactive charting for clinical score visualization

**AI Integration**
- `openai`: Official OpenAI Python client for GPT-5 API access

### Configuration & Environment

**Environment Variables Required**
- `OPENAI_API_KEY`: Authentication credential for OpenAI API access

**Python Version**: 3.11 or higher required

### External Resources Referenced

**Clinical Standards**
- PHQ-9: Patient Health Questionnaire (validated depression screening tool)
- GAD-7: Generalized Anxiety Disorder assessment (validated anxiety screening tool)

**Crisis Support Services**
- 988 Suicide & Crisis Lifeline
- Crisis Text Line (741741)
- SAMHSA National Helpline
- NAMI (National Alliance on Mental Illness)
- Emergency Services (911)

### Database Architecture

**PostgreSQL with SQLAlchemy ORM** (Added November 20, 2025)
- **Decision**: Integrated PostgreSQL for persistent data storage with SQLAlchemy ORM
- **Rationale**: Enable longitudinal tracking, user accounts, clinician workflows, and historical analysis
- **Connection**: Environment variable `DATABASE_URL` for secure database connectivity

**Database Schema** (`database.py`):
- **Users Table**: Authentication, role-based access (patient/clinician/admin), profile information
- **Assessments Table**: Complete PHQ-9 and GAD-7 response data, scores, triage results, clinician reviews
- **ChatSessions Table**: AI conversation histories linked to assessments, crisis detection timestamps
- **Appointments Table**: Scheduling system for patient-clinician connections

**Authentication System** (`auth.py`):
- **Password Security**: bcrypt hashing via passlib
- **User Management**: Registration, login, role-based authorization
- **Session Tracking**: Last login timestamps, active user status