import streamlit as st
from auth import create_user, authenticate_user
from database import UserRole

def render_login():
    """Render login page."""
    st.title("Login to MindBridge 🔐")
    
    st.markdown("""
    Access your account to view assessment history and track your progress over time.
    """)
    
    st.divider()
    
    with st.form("login_form"):
        username_or_email = st.text_input("Username or Email")
        password = st.text_input("Password", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            login_submitted = st.form_submit_button("Login", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("Create Account", use_container_width=True):
                st.session_state.page = 'register'
                st.rerun()
        
        if login_submitted:
            if not username_or_email or not password:
                st.error("Please enter both username/email and password.")
            else:
                user = authenticate_user(username_or_email, password)
                if user:
                    st.session_state.user_id = user.id
                    st.session_state.username = user.username
                    st.session_state.user_role = user.role.value
                    st.session_state.authenticated = True
                    st.success(f"Welcome back, {user.full_name or user.username}!")
                    st.session_state.page = 'home'
                    st.rerun()
                else:
                    st.error("Invalid username/email or password.")
    
    st.divider()
    
    st.info("""
    **New to MindBridge?**  
    Create an account to save your assessment history and track your mental health journey over time.
    
    **Need help now?**  
    You can still access crisis resources without logging in.
    """)
    
    if st.button("🆘 View Crisis Resources", use_container_width=True):
        st.session_state.page = 'crisis'
        st.rerun()

def render_register():
    """Render registration page."""
    st.title("Create MindBridge Account 📝")
    
    st.markdown("""
    Create an account to save your assessment history and track your progress over time.
    """)
    
    st.divider()
    
    with st.form("register_form"):
        full_name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        password_confirm = st.text_input("Confirm Password", type="password")
        
        role_options = {
            "Patient": UserRole.PATIENT,
            "Clinician": UserRole.CLINICIAN
        }
        role_selection = st.selectbox("I am a:", list(role_options.keys()))
        
        agree = st.checkbox("I agree that this is not a substitute for professional medical care")
        
        col1, col2 = st.columns(2)
        with col1:
            register_submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")
        with col2:
            if st.form_submit_button("Back to Login", use_container_width=True):
                st.session_state.page = 'login'
                st.rerun()
        
        if register_submitted:
            if not all([full_name, email, username, password]):
                st.error("Please fill in all fields.")
            elif password != password_confirm:
                st.error("Passwords do not match.")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters long.")
            elif not agree:
                st.error("Please acknowledge the disclaimer.")
            else:
                selected_role = role_options[role_selection]
                user = create_user(email, username, password, full_name, selected_role)
                if user:
                    st.success("Account created successfully! Please log in.")
                    st.session_state.page = 'login'
                    st.rerun()
                else:
                    st.error("Username or email already exists. Please choose different credentials.")
    
    st.divider()
    
    st.warning("""
    **Privacy & Security:**
    - Your password is securely hashed and never stored in plain text
    - Assessment data is encrypted and stored securely
    - You can delete your account and data at any time
    """)
