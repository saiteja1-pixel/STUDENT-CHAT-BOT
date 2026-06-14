import streamlit as st
import streamlit.components.v1 as components
import base64
from io import BytesIO
from docx import Document

# Custom CSS injector for beautiful aesthetics
def inject_custom_css():
    """
    Injects custom CSS styles to give the app a premium glassmorphic dark theme,
    smooth animations, colored buttons, and premium typography.
    """
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&display=swap');

        /* ═══════════════════════════════════════════
           CORE TYPOGRAPHY
        ═══════════════════════════════════════════ */
        html, body, [class*="css"], .stMarkdown, p, div, span, label {
            font-family: 'Outfit', sans-serif !important;
        }

        /* ═══════════════════════════════════════════
           ANIMATED COSMIC BACKGROUND
        ═══════════════════════════════════════════ */
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #0d0621 0%, #150a2e 30%, #0a1628 60%, #0d0621 100%) !important;
            background-size: 400% 400% !important;
            animation: cosmicShift 18s ease infinite !important;
            position: relative !important;
        }

        [data-testid="stAppViewContainer"]::before {
            content: '';
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background:
                radial-gradient(ellipse 80% 50% at 20% 20%, rgba(99, 40, 255, 0.12) 0%, transparent 60%),
                radial-gradient(ellipse 60% 40% at 80% 80%, rgba(0, 180, 255, 0.10) 0%, transparent 60%),
                radial-gradient(ellipse 50% 60% at 50% 0%, rgba(120, 0, 255, 0.08) 0%, transparent 50%);
            pointer-events: none;
            z-index: 0;
            animation: auraFloat 12s ease-in-out infinite alternate;
        }

        @keyframes cosmicShift {
            0%   { background-position: 0% 50%; }
            50%  { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        @keyframes auraFloat {
            0%   { opacity: 0.7; transform: scale(1); }
            100% { opacity: 1;   transform: scale(1.05); }
        }

        /* ═══════════════════════════════════════════
           MAIN CONTENT WRAPPER
        ═══════════════════════════════════════════ */
        [data-testid="stMain"] {
            position: relative;
            z-index: 1;
        }

        /* ═══════════════════════════════════════════
           PREMIUM GLASSMORPHISM CARD
        ═══════════════════════════════════════════ */
        .glass-card {
            background: linear-gradient(135deg, rgba(30, 20, 80, 0.55) 0%, rgba(10, 30, 80, 0.45) 100%);
            border-radius: 20px;
            border: 1px solid rgba(100, 160, 255, 0.18);
            padding: 28px;
            margin: 18px 0;
            box-shadow:
                0 8px 32px rgba(0, 0, 0, 0.4),
                0 0 0 1px rgba(255, 255, 255, 0.03) inset,
                0 1px 0 rgba(255, 255, 255, 0.08) inset;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            transition: all 0.4s cubic-bezier(0.23, 1, 0.32, 1);
            position: relative;
            overflow: hidden;
        }

        .glass-card::before {
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(100, 160, 255, 0.5), transparent);
        }

        .glass-card:hover {
            border-color: rgba(100, 160, 255, 0.35);
            box-shadow:
                0 20px 60px rgba(0, 0, 0, 0.5),
                0 0 40px rgba(74, 143, 247, 0.12),
                0 0 0 1px rgba(255, 255, 255, 0.05) inset;
            transform: translateY(-4px);
        }

        /* ═══════════════════════════════════════════
           GRADIENT HEADINGS
        ═══════════════════════════════════════════ */
        .gradient-text {
            background: linear-gradient(135deg, #00d4ff 0%, #7b61ff 50%, #ff6fd8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: 900;
            font-size: 2.6rem;
            margin-bottom: 16px;
            letter-spacing: -0.02em;
            line-height: 1.15;
            filter: drop-shadow(0 0 20px rgba(0, 212, 255, 0.3));
        }

        .gradient-subtext {
            background: linear-gradient(135deg, #4a8ff7 0%, #a78bfa 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-weight: 800;
            font-size: 1.85rem;
            margin-bottom: 12px;
            letter-spacing: -0.01em;
        }

        /* ═══════════════════════════════════════════
           NEON GLOW BUTTONS
        ═══════════════════════════════════════════ */
        .stButton > button {
            background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #06b6d4 100%) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.03em !important;
            border: 1px solid rgba(100, 180, 255, 0.4) !important;
            border-radius: 12px !important;
            padding: 12px 28px !important;
            transition: all 0.35s cubic-bezier(0.23, 1, 0.32, 1) !important;
            box-shadow:
                0 4px 20px rgba(59, 130, 246, 0.35),
                0 0 0 1px rgba(255, 255, 255, 0.06) inset !important;
            position: relative !important;
            overflow: hidden !important;
        }

        .stButton > button::before {
            content: '';
            position: absolute;
            top: 0; left: -100%;
            width: 100%; height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent);
            transition: left 0.5s ease;
        }

        .stButton > button:hover {
            transform: translateY(-3px) scale(1.02) !important;
            box-shadow:
                0 8px 35px rgba(59, 130, 246, 0.55),
                0 0 20px rgba(0, 212, 255, 0.25),
                0 0 0 1px rgba(255, 255, 255, 0.1) inset !important;
            border-color: rgba(0, 212, 255, 0.6) !important;
        }

        .stButton > button:hover::before {
            left: 100%;
        }

        .stButton > button:active {
            transform: translateY(-1px) scale(0.99) !important;
        }

        /* ═══════════════════════════════════════════
           INPUT TEXT VISIBILITY — MAXIMUM SPECIFICITY
        ═══════════════════════════════════════════ */
        html body .stApp input:not([type="checkbox"]):not([type="radio"]):not([type="range"]),
        html body .stApp textarea,
        html body section[data-testid="stSidebar"] input:not([type="checkbox"]):not([type="radio"]):not([type="range"]),
        html body section[data-testid="stSidebar"] textarea,
        html body .stApp [data-baseweb="input"] input,
        html body .stApp [data-baseweb="textarea"] textarea,
        html body .stApp [data-testid="stTextInput"] input,
        html body .stApp [data-testid="stTextArea"] textarea,
        html body .stApp [data-testid="stNumberInput"] input,
        html body .stApp [data-testid="stForm"] input,
        html body .stApp [data-testid="stForm"] textarea,
        html body .stApp .stTextInput input,
        html body .stApp .stTextArea textarea,
        html body .stApp .stTextInput > div > div > input,
        html body .stApp .stTextArea > div > div > textarea {
            background-color: #f0f4ff !important;
            background: #f0f4ff !important;
            color: #0f0f1a !important;
            -webkit-text-fill-color: #0f0f1a !important;
            caret-color: #3b82f6 !important;
            border: 2px solid rgba(74, 143, 247, 0.5) !important;
            border-radius: 10px !important;
            opacity: 1 !important;
            font-family: 'Outfit', sans-serif !important;
            font-size: 0.95rem !important;
            transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
        }

        html body .stApp input::placeholder,
        html body .stApp textarea::placeholder,
        html body section[data-testid="stSidebar"] input::placeholder,
        html body section[data-testid="stSidebar"] textarea::placeholder {
            color: rgba(15, 15, 40, 0.38) !important;
            -webkit-text-fill-color: rgba(15, 15, 40, 0.38) !important;
            opacity: 1 !important;
        }

        html body .stApp input:not([type="checkbox"]):not([type="radio"]):not([type="range"]):focus,
        html body .stApp textarea:focus,
        html body .stApp [data-testid="stTextInput"] input:focus,
        html body .stApp [data-testid="stTextArea"] textarea:focus {
            border: 2px solid #00d4ff !important;
            box-shadow: 0 0 0 3px rgba(0, 212, 255, 0.18), 0 0 20px rgba(0, 212, 255, 0.2) !important;
            background-color: #ffffff !important;
            background: #ffffff !important;
            color: #0f0f1a !important;
            -webkit-text-fill-color: #0f0f1a !important;
            outline: none !important;
        }

        .animated-module input,
        .animated-module textarea {
            background-color: #f0f4ff !important;
            color: #0f0f1a !important;
            -webkit-text-fill-color: #0f0f1a !important;
        }

        /* ═══════════════════════════════════════════
           INPUT LABELS (only text/textarea/number/select widgets)
        ═══════════════════════════════════════════ */
        .stApp [data-testid="stTextInput"] label,
        .stApp [data-testid="stTextArea"] label,
        .stApp [data-testid="stNumberInput"] label,
        .stApp [data-testid="stSelectbox"] label,
        .stApp [data-testid="stWidgetLabel"] p {
            color: #a5b8ff !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
            margin-bottom: 6px !important;
        }

        /* ═══════════════════════════════════════════
           SELECTBOX / DROPDOWN
        ═══════════════════════════════════════════ */
        .stApp [data-baseweb="select"] > div,
        .stApp [data-testid="stSelectbox"] > div > div {
            background: rgba(20, 30, 80, 0.7) !important;
            border: 2px solid rgba(74, 143, 247, 0.4) !important;
            border-radius: 10px !important;
            color: #e0eaff !important;
        }

        .stApp [data-baseweb="select"] span,
        .stApp [data-baseweb="select"] div[class*="ValueContainer"] {
            color: #e0eaff !important;
            -webkit-text-fill-color: #e0eaff !important;
        }

        /* ═══════════════════════════════════════════
           TABS
        ═══════════════════════════════════════════ */
        .stTabs [data-baseweb="tab-list"] {
            background: rgba(15, 10, 40, 0.5) !important;
            border-radius: 12px !important;
            padding: 4px !important;
            gap: 4px !important;
            border: 1px solid rgba(74, 143, 247, 0.2) !important;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px !important;
            color: #8fa4d6 !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #1e40af, #3b82f6) !important;
            color: #ffffff !important;
            box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
        }

        /* ═══════════════════════════════════════════
           SIDEBAR — PREMIUM DARK GLASS
        ═══════════════════════════════════════════ */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #100828 0%, #0d1a35 100%) !important;
            border-right: 1px solid rgba(74, 143, 247, 0.15) !important;
            box-shadow: 4px 0 30px rgba(0, 0, 0, 0.4) !important;
        }

        section[data-testid="stSidebar"] h2 {
            background: linear-gradient(135deg, #00d4ff, #7b61ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
        }

        section[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
        section[data-testid="stSidebar"] [data-testid="stTextInput"] label {
            color: #8fa4d6 !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
        }

        section[data-testid="stSidebar"] [data-baseweb="select"] > div {
            background: rgba(255,255,255,0.06) !important;
            border: 1px solid rgba(100, 160, 255, 0.25) !important;
            border-radius: 10px !important;
        }

        section[data-testid="stSidebar"] [data-baseweb="select"] span {
            color: #c8d8ff !important;
            -webkit-text-fill-color: #c8d8ff !important;
        }

        /* ═══════════════════════════════════════════
           CUSTOM ALERT BADGES
        ═══════════════════════════════════════════ */
        .custom-alert {
            padding: 14px 18px;
            border-radius: 12px;
            margin: 12px 0;
            border-left: 4px solid;
            backdrop-filter: blur(10px);
            font-weight: 500;
        }

        .success-alert {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(5, 150, 105, 0.08));
            border-left-color: #10b981;
            color: #6ee7b7;
            box-shadow: 0 0 20px rgba(16, 185, 129, 0.1);
        }

        .warning-alert {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.12), rgba(37, 99, 235, 0.08));
            border-left-color: #3b82f6;
            color: #93c5fd;
            box-shadow: 0 0 20px rgba(59, 130, 246, 0.1);
        }

        .error-alert {
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.12), rgba(220, 38, 38, 0.08));
            border-left-color: #ef4444;
            color: #fca5a5;
            box-shadow: 0 0 20px rgba(239, 68, 68, 0.1);
        }

        /* ═══════════════════════════════════════════
           STREAMLIT NATIVE ELEMENTS OVERRIDE
        ═══════════════════════════════════════════ */
        /* Markdown text */
        .stMarkdown p, .stMarkdown li, .stMarkdown span {
            color: #c8d8ff !important;
            line-height: 1.75 !important;
        }

        /* Headers inside content */
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
            color: #e8f0ff !important;
            font-weight: 800 !important;
        }

        /* Divider */
        hr {
            border-color: rgba(74, 143, 247, 0.15) !important;
            margin: 20px 0 !important;
        }

        /* Code blocks */
        .stMarkdown code, .stMarkdown pre {
            background: rgba(0, 212, 255, 0.06) !important;
            border: 1px solid rgba(0, 212, 255, 0.15) !important;
            border-radius: 8px !important;
            color: #7dd3fc !important;
        }

        /* Streamlit info/success/error boxes */
        .stAlert {
            border-radius: 12px !important;
            border-left-width: 4px !important;
        }

        /* Caption text */
        .stApp [data-testid="stCaptionContainer"] p,
        .stApp .stCaption p {
            color: #6b7db3 !important;
        }

        /* Spinner */
        .stSpinner > div {
            border-top-color: #00d4ff !important;
        }

        /* File uploader */
        [data-testid="stFileUploader"] {
            border: 2px dashed rgba(74, 143, 247, 0.35) !important;
            border-radius: 14px !important;
            background: rgba(20, 30, 80, 0.3) !important;
            transition: all 0.3s ease !important;
        }

        [data-testid="stFileUploader"]:hover {
            border-color: rgba(0, 212, 255, 0.55) !important;
            background: rgba(20, 30, 80, 0.45) !important;
        }

        /* Scrollbar */
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: rgba(255,255,255,0.03); }
        ::-webkit-scrollbar-thumb { background: rgba(74, 143, 247, 0.35); border-radius: 10px; }
        ::-webkit-scrollbar-thumb:hover { background: rgba(74, 143, 247, 0.6); }

        /* ═══════════════════════════════════════════
           ANIMATIONS
        ═══════════════════════════════════════════ */
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(24px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        @keyframes glowPulse {
            0%, 100% { box-shadow: 0 0 15px rgba(0, 212, 255, 0.15); }
            50%       { box-shadow: 0 0 35px rgba(0, 212, 255, 0.35); }
        }

        @keyframes shimmer {
            0%   { background-position: -200% center; }
            100% { background-position: 200% center; }
        }

        .animated-module {
            animation: fadeInUp 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }

        /* Neon glow on cards inside animated-module */
        .animated-module .glass-card {
            animation: glowPulse 4s ease-in-out infinite;
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
    _inject_input_color_fix_script()


def _inject_input_color_fix_script():
    """Force visible dark text with white background for Streamlit widget rendering.
    Uses inline style injection via JS as a belt-and-suspenders approach on top of CSS.
    """
    components.html(
        """
        <script>
        (function () {
            const parent = window.parent;
            const doc = parent.document;

            // Avoid duplicate injection
            if (parent.__studentChatbotInputFixV2) return;
            parent.__studentChatbotInputFixV2 = true;

            // Inject a <style> tag into the parent document with max-specificity rules
            const style = doc.createElement("style");
            style.id = "student-chatbot-input-fix-v2";
            style.textContent = `
                html body .stApp input:not([type="checkbox"]):not([type="radio"]):not([type="range"]),
                html body .stApp textarea,
                html body section[data-testid="stSidebar"] input:not([type="checkbox"]):not([type="radio"]):not([type="range"]),
                html body section[data-testid="stSidebar"] textarea,
                html body .stApp [data-baseweb="input"] input,
                html body .stApp [data-baseweb="textarea"] textarea,
                html body .stApp [data-testid="stTextInput"] input,
                html body .stApp [data-testid="stTextArea"] textarea,
                html body .stApp [data-testid="stNumberInput"] input {
                    background-color: #ffffff !important;
                    background: #ffffff !important;
                    color: #111111 !important;
                    -webkit-text-fill-color: #111111 !important;
                    caret-color: #111111 !important;
                    border: 2px solid #4a8ff7 !important;
                    border-radius: 8px !important;
                    opacity: 1 !important;
                }
                html body .stApp input::placeholder,
                html body .stApp textarea::placeholder,
                html body section[data-testid="stSidebar"] input::placeholder,
                html body section[data-testid="stSidebar"] textarea::placeholder {
                    color: rgba(0,0,0,0.4) !important;
                    -webkit-text-fill-color: rgba(0,0,0,0.4) !important;
                    opacity: 1 !important;
                }
            `;
            doc.head.appendChild(style);

            // JS inline-style enforcer (catches dynamically rendered widgets)
            const SELECTORS = [
                'input[type="text"]',
                'input[type="email"]',
                'input[type="search"]',
                'input[type="number"]',
                'input[type="password"]',
                'input:not([type])',
                'textarea',
            ];

            function applyFix(el) {
                if (!el || el.type === 'checkbox' || el.type === 'radio' || el.type === 'range') return;
                el.style.setProperty('background-color', '#ffffff', 'important');
                el.style.setProperty('background', '#ffffff', 'important');
                el.style.setProperty('color', '#111111', 'important');
                el.style.setProperty('-webkit-text-fill-color', '#111111', 'important');
                el.style.setProperty('caret-color', '#111111', 'important');
                el.style.setProperty('opacity', '1', 'important');
            }

            function fixAllInputs() {
                SELECTORS.forEach(function(sel) {
                    doc.querySelectorAll(sel).forEach(applyFix);
                });
            }

            // Run immediately
            fixAllInputs();

            // Re-run on any DOM mutation (catches Streamlit's reactive re-renders)
            const observer = new MutationObserver(function(mutations) {
                mutations.forEach(function(m) {
                    // Fix newly added nodes
                    m.addedNodes.forEach(function(node) {
                        if (node.nodeType === 1) {
                            if (node.matches && SELECTORS.some(s => node.matches(s))) {
                                applyFix(node);
                            }
                            node.querySelectorAll && SELECTORS.forEach(function(sel) {
                                node.querySelectorAll(sel).forEach(applyFix);
                            });
                        }
                    });
                    // Re-fix if a style attribute was changed on an existing element
                    if (m.type === 'attributes' && m.attributeName === 'style') {
                        const t = m.target;
                        if (t && SELECTORS.some(s => t.matches && t.matches(s))) {
                            applyFix(t);
                        }
                    }
                });
            });

            observer.observe(doc.body, {
                childList: true,
                subtree: true,
                attributes: true,
                attributeFilter: ['style', 'class'],
            });

            // Also fix on focus/input events
            doc.addEventListener('focus', function(e) { applyFix(e.target); }, true);
            doc.addEventListener('input', function(e) { applyFix(e.target); }, true);

            // Delayed sweeps for late-loading widgets
            [300, 700, 1500, 3000].forEach(function(t) {
                setTimeout(fixAllInputs, t);
            });
        })();
        </script>
        """,
        height=0,
        width=0,
    )


# HTML5 Browser-based Text-to-Speech (TTS)
def speak_text(text: str):
    """
    Uses the browser's web speech API to perform client-side text-to-speech.
    """
    # Clean text to prevent Javascript injection syntax errors
    clean_text = text.replace("'", "\\'").replace('"', '\\"').replace("\n", " ").strip()
    html_code = f"""
    <script>
        if ('speechSynthesis' in window) {{
            // Cancel any current utterances first
            window.speechSynthesis.cancel();
            var msg = new SpeechSynthesisUtterance("{clean_text}");
            msg.rate = 1.0;
            msg.pitch = 1.0;
            window.speechSynthesis.speak(msg);
        }}
    </script>
    """
    st.components.v1.html(html_code, height=0)


# HTML5 Browser-based Speech-to-Text (STT) Button
def render_voice_input_button(element_id: str = "voice-input"):
    """
    Renders an HTML5 speech recognizer widget that copies output to the clipboard.
    """
    html_code = f"""
    <div style="font-family: sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; margin: 10px 0;">
        <button id="record-btn-{element_id}" style="
            background: linear-gradient(135deg, #1e5ac8 0%, #2e7dcc 100%);
            color: #ffffff;
            border: 1px solid #4a8ff7;
            border-radius: 25px;
            padding: 8px 16px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(74, 143, 247, 0.3);
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 6px;
        ">
            <span id="mic-icon-{element_id}">🎙️</span>
            <span id="btn-text-{element_id}">Voice Input (Click to Speak)</span>
        </button>
        <div id="status-{element_id}" style="font-size: 11px; color: #888; height: 16px;"></div>
        <textarea id="transcript-{element_id}" style="
            width: 100%;
            height: 60px;
            background-color: rgba(30, 90, 200, 0.1);
            color: #000000;
            border: 1px solid rgba(74, 143, 247, 0.3);
            border-radius: 6px;
            padding: 6px;
            font-size: 12px;
            resize: none;
            display: none;
        " readonly placeholder="Transcript will appear here..."></textarea>
        <button id="copy-btn-{element_id}" style="
            background-color: transparent;
            color: #4a8ff7;
            border: 1px solid #4a8ff7;
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 10px;
            cursor: pointer;
            display: none;
            transition: all 0.2s;
        ">Copy to Clipboard</button>
    </div>
    
    <script>
        const recordBtn = document.getElementById('record-btn-{element_id}');
        const btnText = document.getElementById('btn-text-{element_id}');
        const micIcon = document.getElementById('mic-icon-{element_id}');
        const statusDiv = document.getElementById('status-{element_id}');
        const transcriptArea = document.getElementById('transcript-{element_id}');
        const copyBtn = document.getElementById('copy-btn-{element_id}');
        
        let recognition;
        let isRecording = false;
        
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {{
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';
            
            recognition.onstart = () => {{
                isRecording = true;
                btnText.innerText = 'Listening...';
                recordBtn.style.background = 'linear-gradient(135deg, #4a8ff7 0%, #2e7dcc 100%)';
                recordBtn.style.boxShadow = '0 0 15px rgba(74, 143, 247, 0.6)';
                micIcon.style.animation = 'pulse 1.2s infinite';
                statusDiv.innerText = 'Speak now...';
            }};
            
            recognition.onend = () => {{
                isRecording = false;
                btnText.innerText = 'Voice Input (Click to Speak)';
                recordBtn.style.background = 'linear-gradient(135deg, #1e5ac8 0%, #2e7dcc 100%)';
                recordBtn.style.boxShadow = '0 4px 15px rgba(74, 143, 247, 0.3)';
                micIcon.style.animation = 'none';
            }};
            
            recognition.onerror = (event) => {{
                statusDiv.innerText = 'Error: ' + event.error;
            }};
            
            recognition.onresult = (event) => {{
                const resultText = event.results[0][0].transcript;
                transcriptArea.value = resultText;
                transcriptArea.style.display = 'block';
                copyBtn.style.display = 'inline-block';
                statusDiv.innerText = 'Recognized!';
                
                // Copy automatically to clipboard
                navigator.clipboard.writeText(resultText).then(() => {{
                    statusDiv.innerText = 'Transcribed and copied! Press Ctrl+V to paste.';
                }}).catch(err => {{
                    statusDiv.innerText = 'Click Copy below, then paste.';
                }});
            }};
            
            recordBtn.addEventListener('click', () => {{
                if (isRecording) {{
                    recognition.stop();
                }} else {{
                    recognition.start();
                }}
            }});
            
            copyBtn.addEventListener('click', () => {{
                navigator.clipboard.writeText(transcriptArea.value);
                statusDiv.innerText = 'Copied to clipboard!';
            }});
        }} else {{
            statusDiv.innerText = 'Speech Recognition not supported in this browser.';
            recordBtn.disabled = true;
            recordBtn.style.opacity = 0.5;
        }}
    </script>
    
    <style>
        @keyframes pulse {{
            0% {{ transform: scale(1); }}
            50% {{ transform: scale(1.1); opacity: 0.8; }}
            100% {{ transform: scale(1); }}
        }}
    </style>
    """
    st.components.v1.html(html_code, height=180)


# Document Download Helpers
def create_text_downloader(text_content: str, filename: str, label: str = "📥 Download Output") -> str:
    """
    Generates a Streamlit download button for plain text content.
    """
    return st.download_button(
        label=label,
        data=text_content,
        file_name=filename,
        mime="text/plain"
    )


def create_docx_downloader(markdown_content: str, filename: str, label: str = "📥 Download Word Report") -> str:
    """
    Converts markdown text to a structured .docx file and generates a Streamlit download button.
    """
    doc = Document()
    
    # Simple markdown-to-docx parser
    lines = markdown_content.split("\n")
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("### "):
            doc.add_heading(stripped[4:], level=3)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:], level=2)
        elif stripped.startswith("# "):
            doc.add_heading(stripped[2:], level=1)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            doc.add_paragraph(stripped[2:], style='List Bullet')
        elif stripped:
            doc.add_paragraph(stripped)
            
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    
    return st.download_button(
        label=label,
        data=bio.getvalue(),
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
