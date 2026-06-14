import streamlit as st
import json
import pypdf
from utils.llm_factory import get_llm_response
from utils.ui_helper import create_text_downloader

def extract_text_from_pdf(file_file):
    try:
        reader = pypdf.PdfReader(file_file)
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
        return text.strip()
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return ""

def show_quiz_generator():
    st.markdown('<div class="animated-module">', unsafe_allow_html=True)
    st.markdown('<div class="gradient-text">❓ Interactive Quiz Generator</div>', unsafe_allow_html=True)
    st.write("Construct self-assessment quizzes from your notes or lecture PDFs. Answer them interactively inside the app!")

    # Inputs
    input_method = st.radio("Choose Input Method for Quiz Generation:", ["Paste Notes", "Upload Lecture PDF"], horizontal=True, key="quiz_input_method")
    
    source_text = ""
    if input_method == "Paste Notes":
        source_text = st.text_area("Paste text here to generate quiz:", height=200, placeholder="Enter syllabus, notes, or text...", key="quiz_paste_text")
    else:
        uploaded_file = st.file_uploader("Upload Lecture PDF:", type=["pdf"], key="quiz_upload_pdf")
        if uploaded_file is not None:
            with st.spinner("Extracting PDF text..."):
                source_text = extract_text_from_pdf(uploaded_file)
                if source_text:
                    st.success("Extracted text successfully!")
                else:
                    st.error("Could not extract text from PDF.")

    # Selection parameters
    col1, col2, col3 = st.columns(3)
    with col1:
        quiz_type = st.selectbox("Quiz Type:", ["MCQ (Multiple Choice)", "True / False", "Fill in the Blanks", "Mix of All"], key="quiz_select_type")
    with col2:
        q_count = st.number_input("Number of Questions:", min_value=1, max_value=20, value=5, step=1, key="quiz_select_count")
    with col3:
        difficulty = st.selectbox("Difficulty Level:", ["Easy", "Medium", "Hard"], key="quiz_difficulty")

    # Clear previous quiz if parameters change
    if st.button("🚀 Generate Quiz", key="btn-generate-quiz"):
        if not source_text.strip():
            st.warning("Please provide study materials first!")
            st.markdown('</div>', unsafe_allow_html=True)
            return

        with st.spinner("Creating quiz..."):
            # Map type representation
            type_instruction = ""
            if quiz_type == "MCQ (Multiple Choice)":
                type_instruction = "Generate only multiple choice questions (MCQ) with 4 options."
            elif quiz_type == "True / False":
                type_instruction = "Generate only True or False questions (TF)."
            elif quiz_type == "Fill in the Blanks":
                type_instruction = "Generate only fill in the blank questions (FITB) where the answer is a short word or phrase."
            else:
                type_instruction = "Generate a mix of Multiple Choice (MCQ), True/False (TF), and Fill in the Blanks (FITB)."

            system_instruction = """You are a professional academic quiz creator. You must output the quiz strictly in JSON format.
            The JSON structure must be:
            {
              "questions": [
                {
                  "question": "Question text...",
                  "options": ["Option A", "Option B", "Option C", "Option D"],
                  "answer": "The exact correct answer content matching one of the options or a short blank string",
                  "type": "MCQ"
                }
              ]
            }
            Rules:
            1. For True/False questions (TF), options must be exactly ["True", "False"], and the type must be "TF".
            2. For Fill in the Blanks (FITB), options must be empty [] and type must be "FITB". The question must contain a blank represented by "___".
            3. The "answer" field must contain the correct option text or correct word.
            Do not output any introductory or summary text. Output ONLY the raw JSON string."""

            prompt = f"""
            Create a {difficulty} level quiz based on the following text.
            Count: {q_count} questions.
            Type restriction: {type_instruction}
            
            Source Material:
            {source_text}
            """
            
            try:
                response = get_llm_response(prompt, system_instruction=system_instruction, json_mode=True)
                quiz_json = json.loads(response)
                
                # Store in session state
                st.session_state["active_quiz"] = quiz_json
                st.session_state["user_answers"] = {}
                st.session_state["quiz_submitted"] = False
                st.success("Quiz generated successfully!")
            except Exception as e:
                st.error(f"Error compiling quiz. Try generating again. Details: {e}")
                # Log response to help debug if JSON decode failed
                if 'response' in locals():
                    st.text_area("Debugging Raw Response:", response, height=100)

    # Render Active Quiz
    if "active_quiz" in st.session_state and st.session_state["active_quiz"]:
        quiz = st.session_state["active_quiz"]
        questions = quiz.get("questions", [])
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("✍️ Self-Assessment Quiz")
        
        # User Answer Form
        for i, q in enumerate(questions):
            q_text = q.get("question", "")
            q_type = q.get("type", "MCQ")
            options = q.get("options", [])
            
            st.markdown(f"**Q{i+1}: {q_text}**")
            
            # Key for session state
            ans_key = f"q_ans_{i}"
            
            if q_type == "MCQ":
                # Render MCQ
                st.radio(
                    "Select your answer:",
                    options,
                    index=None,
                    key=ans_key,
                    label_visibility="collapsed"
                )
            elif q_type == "TF":
                # Render TF
                st.radio(
                    "Select True or False:",
                    ["True", "False"],
                    index=None,
                    key=ans_key,
                    label_visibility="collapsed"
                )
            elif q_type == "FITB":
                # Render FITB
                st.text_input(
                    "Type your answer:",
                    placeholder="Enter fill-in blank word...",
                    key=ans_key,
                    label_visibility="collapsed"
                )
            st.write("") # Spacer

        # Submit Action
        if st.button("✅ Submit Answers", key="btn-submit-quiz"):
            st.session_state["quiz_submitted"] = True

        # Grading and feedback
        if st.session_state.get("quiz_submitted", False):
            score = 0
            feedback_elements = []
            
            st.markdown("### 📊 Quiz Results")
            for i, q in enumerate(questions):
                correct_ans = q.get("answer", "").strip().lower()
                user_ans_val = st.session_state.get(f"q_ans_{i}", "")
                user_ans = str(user_ans_val).strip().lower() if user_ans_val else ""
                
                is_correct = (user_ans == correct_ans)
                if is_correct:
                    score += 1
                    
                q_text = q.get("question", "")
                options_str = f" Options: {q.get('options')}" if q.get('options') else ""
                
                # Build block review
                if is_correct:
                    st.markdown(
                        f"""<div class="custom-alert success-alert">
                        <b>Q{i+1} Correct!</b><br/>
                        Question: {q_text}<br/>
                        Your answer: <i>"{user_ans_val}"</i>
                        </div>""", 
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f"""<div class="custom-alert error-alert">
                        <b>Q{i+1} Incorrect</b><br/>
                        Question: {q_text}<br/>
                        Your answer: <i>"{user_ans_val or 'No Answer'}"</i><br/>
                        Correct answer: <b>"{q.get('answer')}"</b>
                        </div>""", 
                        unsafe_allow_html=True
                    )
            
            # Display Score Box
            percent = (score / len(questions)) * 100
            st.subheader(f"Final Score: {score} / {len(questions)} ({percent:.1f}%)")
            if percent == 100:
                st.balloons()
                st.success("Perfect! You've mastered this material!")
            elif percent >= 70:
                st.success("Great job! You have a solid understanding!")
            else:
                st.warning("Good attempt! Review the material and try again.")
                
            # Export options
            raw_quiz_txt = ""
            for idx, item in enumerate(questions):
                raw_quiz_txt += f"Q{idx+1}: {item.get('question')}\n"
                if item.get('options'):
                    for opt in item.get('options'):
                        raw_quiz_txt += f"  - {opt}\n"
                raw_quiz_txt += f"Correct Answer: {item.get('answer')}\n\n"
            
            create_text_downloader(raw_quiz_txt, "Academic_Quiz.txt", "📥 Download Quiz Questions & Answers")
            
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
