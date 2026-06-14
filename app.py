import os
import uuid
from urllib.parse import urlencode

import requests
import streamlit as st

# Set page config FIRST to prevent Streamlit errors
st.set_page_config(
    page_title="Student Chat Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Create folders needed for uploads/caching
os.makedirs("uploads", exist_ok=True)

# Import local modules and utilities
from utils.ui_helper import inject_custom_css
from utils.auth_helper import verify_user, register_user
from modules.summarizer import show_summarizer
from modules.quiz_generator import show_quiz_generator
from modules.coding_helper import show_coding_helper
from modules.resume_analyzer import show_resume_analyzer
from modules.pdf_qa import show_pdf_qa
from modules.research_assistant import show_research_assistant

# Inject custom styles (gradient text, glassmorphism, animations)
inject_custom_css()

# Session State Initialization
if "api_provider" not in st.session_state:
    st.session_state["api_provider"] = "gemini"
if "gemini_api_key" not in st.session_state:
    st.session_state["gemini_api_key"] = ""
if "openai_api_key" not in st.session_state:
    st.session_state["openai_api_key"] = ""
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "auth_method" not in st.session_state:
    st.session_state["auth_method"] = ""
if "auth_user" not in st.session_state:
    st.session_state["auth_user"] = ""
if "oauth_state" not in st.session_state:
    st.session_state["oauth_state"] = ""
if "show_logout_page" not in st.session_state:
    st.session_state["show_logout_page"] = False

REDIRECT_URI = os.getenv("OAUTH_REDIRECT_URI", "http://localhost:8501/")
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID", "")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET", "")

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
GITHUB_AUTH_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_URL = "https://api.github.com/user"


def oauth_configured(provider: str) -> bool:
    if provider == "google":
        return bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)
    if provider == "github":
        return bool(GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET)
    return False


def build_oauth_url(provider: str) -> str:
    if not oauth_configured(provider):
        return ""

    code_state = f"{provider}:{uuid.uuid4()}"
    st.session_state["oauth_state"] = code_state
    if provider == "google":
        params = {
            "client_id": GOOGLE_CLIENT_ID,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "select_account",
            "state": code_state,
        }
        return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"

    if provider == "github":
        params = {
            "client_id": GITHUB_CLIENT_ID,
            "redirect_uri": REDIRECT_URI,
            "scope": "read:user user:email",
            "state": code_state,
        }
        return f"{GITHUB_AUTH_URL}?{urlencode(params)}"

    return ""


def exchange_google_code(code: str) -> dict:
    token_payload = {
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI,
    }
    token_response = requests.post(GOOGLE_TOKEN_URL, data=token_payload, headers={"Content-Type": "application/x-www-form-urlencoded"})
    token_response.raise_for_status()
    tokens = token_response.json()
    access_token = tokens.get("access_token")
    if not access_token:
        raise ValueError("Google token exchange failed")
    user_response = requests.get(GOOGLE_USERINFO_URL, headers={"Authorization": f"Bearer {access_token}"})
    user_response.raise_for_status()
    return user_response.json()


def exchange_github_code(code: str) -> dict:
    token_payload = {
        "client_id": GITHUB_CLIENT_ID,
        "client_secret": GITHUB_CLIENT_SECRET,
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "state": st.session_state.get("oauth_state", ""),
    }
    token_response = requests.post(GITHUB_TOKEN_URL, data=token_payload, headers={"Accept": "application/json"})
    token_response.raise_for_status()
    token_data = token_response.json()
    access_token = token_data.get("access_token")
    if not access_token:
        raise ValueError("GitHub token exchange failed")
    user_response = requests.get(GITHUB_USER_URL, headers={"Authorization": f"Bearer {access_token}", "Accept": "application/vnd.github+json"})
    user_response.raise_for_status()
    return user_response.json()


def handle_oauth_callback():
    params = st.query_params
    code = params.get("code", [""])[0]
    state = params.get("state", [""])[0]
    if not code or not state:
        return

    expected_state = st.session_state.get("oauth_state", "")
    if state != expected_state:
        st.error("OAuth state mismatch. Please try logging in again.")
        return

    provider = state.split(":", 1)[0]
    try:
        if provider == "google":
            profile = exchange_google_code(code)
            st.session_state["auth_method"] = "Google"
            st.session_state["auth_user"] = profile.get("email", profile.get("name", "Google User"))
        elif provider == "github":
            profile = exchange_github_code(code)
            st.session_state["auth_method"] = "GitHub"
            st.session_state["auth_user"] = profile.get("login", profile.get("name", "GitHub User"))
        else:
            st.error("Unsupported OAuth provider")
            return

        st.session_state["logged_in"] = True
        st.query_params.clear()
        st.rerun()
    except Exception as exc:
        st.error(f"Authentication failed: {exc}")




def render_logout_page():
    st.markdown(
        """
        <div style='background: rgba(17, 10, 35, 0.95); padding: 40px; border-radius: 24px; border: 1px solid rgba(74, 143, 247, 0.3); margin: 50px auto; max-width: 600px; text-align: center; box-shadow: 0 20px 60px rgba(10, 8, 30, 0.35);'>
            <h1 style='margin:0; font-size: 2.5rem; font-weight: 900; color: #ffffff;'>🚪 Logged Out</h1>
            <p style='color: #a0b4ff; font-size: 1.1rem; line-height: 1.7; margin: 20px 0 30px;'>
                You have successfully signed out of your Student Chat Bot session. 
                Thank you for using the platform! Your temporary data and cache have been secured.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Log In Again", key="login_again_btn", use_container_width=True):
            st.session_state["show_logout_page"] = False
            st.rerun()


def render_login_page():
    st.markdown(
        """
        <div style='background: rgba(17, 10, 35, 0.95); padding: 35px; border-radius: 24px; border: 1px solid rgba(74, 143, 247, 0.3); margin: 30px auto; max-width: 1000px; box-shadow: 0 20px 60px rgba(10, 8, 30, 0.35);'>
            <h1 style='margin:0; font-size: 3rem; font-weight: 900; color: #ffffff;'>🤖 Student Chat Bot</h1>
            <p style='color: #a0b4ff; font-size: 1.05rem; line-height: 1.7; margin: 15px 0 25px;'>Start your study session faster with smart note summarization, PDF Q&A, quizzes, coding help, resume analysis, and research tools.</p>
            <p style='color: #8fa4d6; font-size: 0.95rem; margin: 0;'>Choose one of the options below to enter the app.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.markdown("<h3 style='color: #ffffff; margin-bottom: 20px;'>🌐 Quick Sign-In</h3>", unsafe_allow_html=True)
        
        google_url = build_oauth_url("google")
        github_url = build_oauth_url("github")

        buttons = []
        if google_url:
            buttons.append(
                f"<a href='{google_url}' style='text-decoration:none;'><div style='padding:14px 20px; border-radius:12px; background: linear-gradient(135deg, #4285F4 0%, #2a63b5 100%); color:#fff; font-weight:700; text-align:center; margin-bottom:12px; box-shadow: 0 4px 15px rgba(66, 133, 244, 0.3);'>Continue with Google</div></a>"
            )
        else:
            buttons.append(
                "<div style='padding:14px 20px; border-radius:12px; background: rgba(255,255,255,0.06); color:#9aa6d8; font-weight:700; text-align:center; opacity:0.6; margin-bottom:12px;'>Google OAuth not configured</div>"
            )

        if github_url:
            buttons.append(
                f"<a href='{github_url}' style='text-decoration:none;'><div style='padding:14px 20px; border-radius:12px; background: linear-gradient(135deg, #24292f 0%, #4a4c52 100%); color:#fff; font-weight:700; text-align:center; margin-bottom:12px; box-shadow: 0 4px 15px rgba(36, 41, 47, 0.3);'>Continue with GitHub</div></a>"
            )
        else:
            buttons.append(
                "<div style='padding:14px 20px; border-radius:12px; background: rgba(255,255,255,0.06); color:#9aa6d8; font-weight:700; text-align:center; opacity:0.6; margin-bottom:12px;'>GitHub OAuth not configured</div>"
            )

        st.markdown(
            f"""
            <div style='display:flex; flex-direction:column; gap:6px;'>
                {''.join(buttons)}
            </div>
            """,
            unsafe_allow_html=True,
        )
            
        st.markdown("<div style='text-align:center; color:#8fa4d6; margin: 15px 0;'>— OR —</div>", unsafe_allow_html=True)
        st.markdown("<p style='color: #8fa4d6; font-size: 0.9rem;'>No account? You can proceed with a temporary guest session.</p>", unsafe_allow_html=True)
        if st.button("✨ Start without login (Guest)", key="login_guest", use_container_width=True):
            st.session_state["logged_in"] = True
            st.session_state["auth_method"] = "Guest"
            st.session_state["auth_user"] = "Guest User"
            st.rerun()

    with col2:
        st.markdown("<h3 style='color: #ffffff; margin-bottom: 20px;'>🔑 Account Sign-In</h3>", unsafe_allow_html=True)
        
        tab_login, tab_register = st.tabs(["🔐 Log In", "📝 Sign Up"])
        
        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email Address", placeholder="student@example.com", key="login_email")
                password = st.text_input("Password", type="password", placeholder="••••••••", key="login_pwd")
                submit_login = st.form_submit_button("Sign In", use_container_width=True)
                
                if submit_login:
                    if not email or not password:
                        st.error("Please fill in both email and password fields.")
                    elif verify_user(email, password):
                        st.session_state["logged_in"] = True
                        st.session_state["auth_method"] = "Email/Password"
                        st.session_state["auth_user"] = email.strip().lower()
                        st.session_state["show_logout_page"] = False
                        st.success("Successfully logged in!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password. Please try again.")
            
            st.caption("💡 Seeded user: `student@example.com` / `password123`")
                        
        with tab_register:
            with st.form("register_form", clear_on_submit=False):
                reg_email = st.text_input("Email Address", placeholder="new_student@example.com", key="reg_email")
                reg_password = st.text_input("Password", type="password", placeholder="•••••••• (min 6 chars)", key="reg_pwd")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="••••••••", key="confirm_pwd")
                submit_register = st.form_submit_button("Create Account", use_container_width=True)
                
                if submit_register:
                    if reg_password != confirm_password:
                        st.error("Passwords do not match. Please verify.")
                    else:
                        success, message = register_user(reg_email, reg_password)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)


handle_oauth_callback()

# Route to logout page if triggered
if st.session_state.get("show_logout_page", False):
    render_logout_page()
    st.stop()

if not st.session_state["logged_in"]:
    render_login_page()
    st.stop()


# --- SIDEBAR CONFIGURATION ---
st.sidebar.markdown('<h2 style="color:#2e7dcc;font-weight:700;">⚙️ Model Settings</h2>', unsafe_allow_html=True)

# Select Provider
provider = st.sidebar.selectbox(
    "AI Provider:",
    ["Google Gemini", "OpenAI"],
    index=0,
    key="select_provider"
)
st.session_state["api_provider"] = "gemini" if provider == "Google Gemini" else "openai"

# API Key Input fields
if st.session_state["api_provider"] == "gemini":
    gemini_key = st.sidebar.text_input(
        "Gemini API Key:",
        type="password",
        value=st.session_state["gemini_api_key"],
        placeholder="AIzaSy...",
        help="Get a free key from Google AI Studio (https://aistudio.google.com/)"
    )
    st.session_state["gemini_api_key"] = gemini_key
else:
    openai_key = st.sidebar.text_input(
        "OpenAI API Key:",
        type="password",
        value=st.session_state["openai_api_key"],
        placeholder="sk-...",
        help="Get an API key from OpenAI Platform Dashboard"
    )
    st.session_state["openai_api_key"] = openai_key

# Divider line
st.sidebar.markdown("<hr style='border:0.5px solid rgba(255,255,255,0.1)'/>", unsafe_allow_html=True)

# Main module navigation
st.sidebar.markdown('<h2 style="color:#2e7dcc;font-weight:700;">🧩 Modules</h2>', unsafe_allow_html=True)
module = st.sidebar.selectbox(
    "Choose Module:",
    [
        "Notes Summarizer",
        "PDF Q&A",
        "Quiz Generator",
        "Coding Helper",
        "Resume Analyzer",
        "Research Assistant"
    ],
    index=0
)



# Logout button
if st.sidebar.button("🚪 Log out", help="Sign out and return to the login screen"):
    st.session_state["logged_in"] = False
    st.session_state["auth_method"] = ""
    st.session_state["auth_user"] = ""
    st.session_state["oauth_state"] = ""
    st.session_state["show_logout_page"] = True
    st.rerun()

# Quick reset button
if st.sidebar.button("🧹 Clear Session Cache", help="Clears loaded PDFs and inputs"):
    keys_to_keep = ["api_provider", "gemini_api_key", "openai_api_key"]
    for key in list(st.session_state.keys()):
        if key not in keys_to_keep:
            del st.session_state[key]
    st.success("Cache cleared!")

# Sidebar Footer
st.sidebar.markdown(
    """
    <div style="position: fixed; bottom: 10px; font-size: 11px; color: #8892b0;">
        🤖 Student Chat Bot v1.0.0
    </div>
    """,
    unsafe_allow_html=True
)

# --- MAIN APP LAYOUT ---
# Header Card
st.markdown(
    f"""
    <div style="background: linear-gradient(135deg, rgba(21, 10, 46, 0.94) 0%, rgba(31, 14, 62, 0.96) 100%); 
                padding: 30px; border-radius: 20px; border: 1px solid rgba(74, 143, 247, 0.22); 
                margin-bottom: 25px; box-shadow: 0 10px 40px rgba(10,0,28,0.45);">
        <h1 style="margin:0; font-size: 2.8rem; font-weight:800; color: #ffffff;">
            🤖 Student Chat Bot
        </h1>
        <p style="margin: 10px 0 0 0; color: #a0b4ff; font-size:1.05rem; font-weight:400;">
            A powerful student assistant for notes, PDFs, quizzes, coding help, resumes, and research.
        </p>
        <p style="margin: 6px 0 0 0; color: #7aa3ff; font-size:0.95rem;">
            Logged in with: <strong>{st.session_state.get('auth_method', '')} ({st.session_state.get('auth_user', '')})</strong>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# API Key validation check
active_key = st.session_state["gemini_api_key"] if st.session_state["api_provider"] == "gemini" else st.session_state["openai_api_key"]

if not active_key.strip():
    # If no key is configured, show a beautiful welcome layout explaining key setup
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 👋 Welcome to Student Chat Bot!")
    st.write(
        """
        To begin using the modules, you'll need to supply an API key in the sidebar.
        Your key is stored only in session memory and is never written to a database.
        """
    )
    
    st.markdown("#### 🔑 How to get a free Google Gemini key:")
    st.markdown(
        """
        1. Navigate to the [Google AI Studio](https://aistudio.google.com/) console.
        2. Sign in with any Google account.
        3. Click **"Get API Key"** and choose to generate a key in a new project.
        4. Copy the generated key and paste it into the **Gemini API Key** field in the sidebar.
        """
    )
    
    st.markdown("#### 🚀 Why use Google Gemini?")
    st.markdown(
        """
        * **Free access**: Standard use is available with generous limits.
        * **Fast responses**: Great for quick summarization and code help.
        * **Large context**: Works well with long PDFs.
        """
    )
    
    st.markdown("---")
    st.info("💡 Enter your API key in the sidebar to unlock the full Student Chat Bot experience.")
    st.markdown('</div>', unsafe_allow_html=True)
else:
    # Router: Load selected module
    if module == "Notes Summarizer":
        show_summarizer()
    elif module == "PDF Q&A":
        show_pdf_qa()
    elif module == "Quiz Generator":
        show_quiz_generator()
    elif module == "Coding Helper":
        show_coding_helper()
    elif module == "Resume Analyzer":
        show_resume_analyzer()
    elif module == "Research Assistant":
        show_research_assistant()
