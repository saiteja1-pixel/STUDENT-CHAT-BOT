import streamlit as st
import pypdf
from utils.llm_factory import get_llm_response
from utils.ui_helper import speak_text, render_voice_input_button, create_text_downloader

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

def show_summarizer():
    st.markdown('<div class="animated-module">', unsafe_allow_html=True)
    st.markdown('<div class="gradient-text">📝 Notes Summarizer</div>', unsafe_allow_html=True)
    st.write("Upload a document or paste your notes to generate a structured summary, key points, and definitions.")
    
    # Text input method selector
    input_method = st.radio("Choose Input Method:", ["Paste Text", "Upload File (PDF / TXT)"], horizontal=True)
    
    notes_text = ""
    
    if input_method == "Paste Text":
        # Voice Input integration
        with st.expander("🎙️ Dictate Notes (Speech-to-Text)"):
            st.write("Click below to dictate. Once done, copy the transcribed text and paste it in the notes field.")
            render_voice_input_button("summarizer-voice")
            
        notes_text = st.text_area("Paste your study notes below:", height=250, placeholder="Type or paste notes here...")
        
    else:
        uploaded_file = st.file_uploader("Upload Notes (PDF or TXT):", type=["pdf", "txt"])
        if uploaded_file is not None:
            with st.spinner("Extracting text..."):
                if uploaded_file.name.endswith(".pdf"):
                    notes_text = extract_text_from_pdf(uploaded_file)
                else:
                    notes_text = str(uploaded_file.read(), "utf-8", errors="ignore")
                
                if notes_text:
                    st.success(f"Successfully extracted {len(notes_text)} characters.")
                    # Show preview
                    with st.expander("👁️ Preview Extracted Text"):
                        st.text(notes_text[:1000] + ("..." if len(notes_text) > 1000 else ""))
                else:
                    st.error("Failed to extract text from the file.")

    if st.button("✨ Generate Summary", key="btn-generate-summary"):
        if not notes_text.strip():
            st.warning("Please provide some notes before generating a summary.")
            st.markdown('</div>', unsafe_allow_html=True)
            return
            
        with st.spinner("Summarizing notes..."):
            prompt = f"""
            You are a world-class academic tutor and summarizing assistant.
            Please summarize the following student notes. Provide your summary in exactly three sections:
            
            1. **Short Summary**: A concise but comprehensive summary paragraph (approx. 3-5 sentences) capturing the core subject.
            2. **Important Points**: 5-10 key bullet points highlighting main arguments, facts, or workflow steps.
            3. **Key Terms**: A list of crucial keywords or concepts mentioned, each formatted as '**[Term]**: [Clear, simplified definition]'.
            
            Here are the notes:
            {notes_text}
            """
            
            try:
                summary_output = get_llm_response(prompt)
                st.session_state["summary_result"] = summary_output
                st.success("Summary Generated!")
            except Exception as e:
                st.error(f"Error generating summary: {e}")
                st.markdown('</div>', unsafe_allow_html=True)
                return

    # Display results if present in session state
    if "summary_result" in st.session_state:
        summary_data = st.session_state["summary_result"]
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📚 Generated Summary Report")
        
        # Audio player
        if st.button("🔊 Read Summary Aloud", key="btn-speak-summary"):
            speak_text(summary_data)
            
        # Display the result formatted nicely
        st.markdown(summary_data)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Download button
        create_text_downloader(summary_data, "Notes_Summary.txt", "📥 Download Notes Summary")
        
    st.markdown('</div>', unsafe_allow_html=True)
