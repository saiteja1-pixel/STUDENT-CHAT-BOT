import streamlit as st
import json
import pypdf
import plotly.graph_objects as go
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

def show_resume_analyzer():
    st.markdown('<div class="animated-module">', unsafe_allow_html=True)
    st.markdown('<div class="gradient-text">📋 ATS Resume Analyzer</div>', unsafe_allow_html=True)
    st.write("Upload your resume in PDF format, specify your target role or job description, and get a professional ATS match report.")

    # Inputs
    uploaded_resume = st.file_uploader("Upload Resume (PDF only):", type=["pdf"], key="resume_uploader")
    target_job = st.text_area("Target Job Title or Job Description:", height=120, placeholder="Example: Senior Python Developer with 2+ years of experience in SQL and React...", key="resume_job_desc")

    if st.button("🔍 Analyze Resume", key="btn-analyze-resume"):
        if uploaded_resume is None:
            st.warning("Please upload a resume first.")
            st.markdown('</div>', unsafe_allow_html=True)
            return
        if not target_job.strip():
            st.warning("Please enter a target role or job description.")
            st.markdown('</div>', unsafe_allow_html=True)
            return

        with st.spinner("Analyzing resume against job description..."):
            resume_text = extract_text_from_pdf(uploaded_resume)
            if not resume_text:
                st.markdown('</div>', unsafe_allow_html=True)
                return

            system_instruction = """You are an expert HR recruiter and ATS (Applicant Tracking System) optimizer.
            Analyze the user's resume text against the target job description and return the output STRICTLY in JSON format.
            The JSON structure must be:
            {
              "ats_score": 75,
              "strengths": ["Skill A", "Skill B"],
              "missing_skills": ["Skill C", "Skill D"],
              "suggestions": ["Add a summary section...", "Highlight project X..."],
              "general_feedback": "A brief overview of the alignment..."
            }
            Ensure the ats_score is an integer between 0 and 100. Strengths should be skills from the resume that align with the job. Missing skills should be keywords from the job description not present on the resume. Do not output any other commentary outside the JSON object."""

            prompt = f"""
            Target Job Description:
            {target_job}
            
            Resume Content:
            {resume_text}
            """

            try:
                response = get_llm_response(prompt, system_instruction=system_instruction, json_mode=True)
                analysis_json = json.loads(response)
                
                st.session_state["resume_analysis"] = analysis_json
                st.success("Analysis complete!")
            except Exception as e:
                st.error(f"Error parsing resume analysis: {e}")

    # Render results
    if "resume_analysis" in st.session_state:
        analysis = st.session_state["resume_analysis"]
        
        score = analysis.get("ats_score", 0)
        strengths = analysis.get("strengths", [])
        missing = analysis.get("missing_skills", [])
        suggestions = analysis.get("suggestions", [])
        feedback = analysis.get("general_feedback", "")

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📊 ATS Evaluation Report")
        
        col1, col2 = st.columns([2, 3])
        
        # Column 1: Plotly Gauge Chart
        with col1:
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = score,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "ATS Score Match", 'font': {'size': 16, 'color': "white"}},
                gauge = {
                    'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
                    'bar': {'color': "#00f2fe"},
                    'bgcolor': "rgba(255, 255, 255, 0.05)",
                    'borderwidth': 2,
                    'bordercolor': "rgba(255, 255, 255, 0.2)",
                    'steps': [
                        {'range': [0, 50], 'color': 'rgba(231, 76, 60, 0.2)'},
                        {'range': [50, 75], 'color': 'rgba(241, 196, 15, 0.2)'},
                        {'range': [75, 100], 'color': 'rgba(46, 204, 113, 0.2)'}
                    ]
                }
            ))
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'color': "white"},
                height=220,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)

        # Column 2: Overview Feedback
        with col2:
            st.write("**Recruiter Feedback:**")
            st.write(feedback)
            if score >= 75:
                st.markdown('<div class="custom-alert success-alert">✅ <b>Excellent Fit:</b> Your resume is well-tailored for this role!</div>', unsafe_allow_html=True)
            elif score >= 50:
                st.markdown('<div class="custom-alert warning-alert">⚠️ <b>Moderate Fit:</b> Consider incorporating key missing terms to improve visibility.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="custom-alert error-alert">❌ <b>Poor Fit:</b> A significant skills gap exists. Revise your experience sections.</div>', unsafe_allow_html=True)

        # Strengths & Missing skills split
        col_s, col_m = st.columns(2)
        with col_s:
            st.markdown("##### ✓ Strengths & Matched Skills")
            if strengths:
                for skill in strengths:
                    st.write(f"🟢 {skill}")
            else:
                st.write("No direct matching skills found.")
                
        with col_m:
            st.markdown("##### ✗ Missing Keywords / Skills")
            if missing:
                for skill in missing:
                    st.write(f"🔴 {skill}")
            else:
                st.write("No missing core skills detected!")

        st.markdown("---")
        
        # Improvement suggestions
        st.markdown("##### 💡 Recommendations for Optimization")
        for sugg in suggestions:
            st.markdown(f"- {sugg}")

        st.markdown('</div>', unsafe_allow_html=True)

        # Generate report text for downloader
        report_text = f"""ATS EVALUATION REPORT
=====================
Match Score: {score}%

SUMMARY FEEDBACK:
{feedback}

STRENGTHS & MATCHED SKILLS:
""" + "\n".join([f"- {s}" for s in strengths]) + """

MISSING KEYWORDS & SKILLS:
""" + "\n".join([f"- {m}" for m in missing]) + """

SUGGESTIONS FOR OPTIMIZATION:
""" + "\n".join([f"- {s}" for s in suggestions])

        create_text_downloader(report_text, "ATS_Resume_Analysis.txt", "📥 Download ATS Analysis Report")

    st.markdown('</div>', unsafe_allow_html=True)
