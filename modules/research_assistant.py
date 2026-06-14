import streamlit as st
from utils.llm_factory import get_llm_response
from utils.ui_helper import create_docx_downloader, create_text_downloader

def show_research_assistant():
    st.markdown('<div class="animated-module">', unsafe_allow_html=True)
    st.markdown('<div class="gradient-text">🔍 AI Research Assistant</div>', unsafe_allow_html=True)
    st.write("Enter a scientific or technical topic. The assistant will generate a structured academic report, complete with key concepts, future scopes, and APA style references.")

    # Input topic
    topic = st.text_input("Enter Research Topic:", placeholder="e.g., Quantum Computing, CRISPR Gene Editing, Edge AI...", key="research_topic")

    if st.button("🔬 Generate Research Report", key="btn-generate-report"):
        if not topic.strip():
            st.warning("Please enter a research topic.")
            st.markdown('</div>', unsafe_allow_html=True)
            return

        with st.spinner(f"Compiling research on '{topic}'..."):
            system_instruction = """You are a rigorous academic researcher and technical writer. Generate a comprehensive research report on the user's topic.
            Follow this markdown structure exactly:
            # Research Report: [Topic Name]
            
            ## 1. Overview
            Provide a deep academic overview of the field and its significance.
            
            ## 2. Key Concepts & Definitions
            List and define 4-5 core technical concepts central to this topic (use bullet points and bold terms).
            
            ## 3. Recent Trends & Breakthroughs
            Highlight key developments and advancements in this domain over the last few years.
            
            ## 4. Open Research Questions
            List 3-4 significant, unsolved challenges or research questions that researchers are actively investigating.
            
            ## 5. Future Scope & Applications
            Discuss potential future applications and where this technology/field is headed.
            
            ## 6. Academic References
            Include 3-5 realistic academic reference listings in standard APA format to serve as a starting point.
            
            Maintain a formal, scientific, and authoritative tone throughout."""

            prompt = f"Write a research report on: {topic}"

            try:
                report = get_llm_response(prompt, system_instruction=system_instruction)
                st.session_state["research_report"] = report
                st.session_state["research_report_topic"] = topic
                st.success("Research Report compiled!")
            except Exception as e:
                st.error(f"Error generating research report: {e}")

    # Display results
    if "research_report" in st.session_state:
        report_data = st.session_state["research_report"]
        topic_name = st.session_state.get("research_report_topic", topic)
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        
        st.markdown(report_data)
        st.markdown('</div>', unsafe_allow_html=True)

        # Downloads columns
        col1, col2 = st.columns(2)
        with col1:
            create_docx_downloader(report_data, f"Research_Report_{topic_name.replace(' ', '_')}.docx", "📥 Download MS Word Report")
        with col2:
            create_text_downloader(report_data, f"Research_Report_{topic_name.replace(' ', '_')}.md", "📥 Download Markdown file")

    st.markdown('</div>', unsafe_allow_html=True)
