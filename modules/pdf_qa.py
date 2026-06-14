import streamlit as st
import pypdf
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from utils.llm_factory import get_llm_response, get_embeddings_model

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

def show_pdf_qa():
    st.markdown('<div class="animated-module">', unsafe_allow_html=True)
    st.markdown('<div class="gradient-text">📄 PDF Q&A (Vector Search)</div>', unsafe_allow_html=True)
    st.write("Upload a PDF document. The app will extract its text, chunk it, index it in a FAISS Vector Database, and answer questions based *strictly* on the content.")

    # Select Embeddings Mode
    embed_choice = st.radio(
        "Select Embeddings Model:",
        ["API Embeddings (Fast, uses Gemini/OpenAI)", "Local Embeddings (Runs locally, requires sentence-transformers download)"],
        index=0,
        horizontal=True,
        key="pdf_embed_choice"
    )
    
    embedding_type = "api" if "API Embeddings" in embed_choice else "local"

    uploaded_pdf = st.file_uploader("Upload Document (PDF only):", type=["pdf"], key="pdf_qa_uploader")

    # Vector Store initialization
    if uploaded_pdf is not None:
        # Check if we need to parse this new file
        file_id = f"{uploaded_pdf.name}_{uploaded_pdf.size}"
        if st.session_state.get("current_pdf_id") != file_id:
            with st.spinner("Extracting text and chunking document..."):
                text = extract_text_from_pdf(uploaded_pdf)
                if not text:
                    st.markdown('</div>', unsafe_allow_html=True)
                    return
                
                # Split text into chunks
                splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
                chunks = splitter.split_text(text)
                st.write(f"Created {len(chunks)} chunks from document.")
                
                st.session_state["pdf_chunks"] = chunks
                st.session_state["current_pdf_id"] = file_id
                
                # Force rebuild vector database
                if "pdf_vectorstore" in st.session_state:
                    del st.session_state["pdf_vectorstore"]
        
        # Build Vector Database if not present
        if "pdf_vectorstore" not in st.session_state and "pdf_chunks" in st.session_state:
            with st.spinner(f"Indexing chunks with FAISS ({embedding_type.upper()} Embeddings)..."):
                try:
                    embed_model = get_embeddings_model(embedding_type)
                    chunks = st.session_state["pdf_chunks"]
                    vectorstore = FAISS.from_texts(chunks, embed_model)
                    st.session_state["pdf_vectorstore"] = vectorstore
                    st.success("Vector Database created and indexed! Ask away.")
                except ImportError as ie:
                    st.error("Missing local packages. If you chose Local Embeddings, please verify sentence-transformers and torch are installed. Alternatively, switch to API Embeddings in the radio select.")
                    st.info("Run: pip install sentence-transformers")
                except Exception as e:
                    st.error(f"Error building vector database: {e}")

    # Question Answering Input
    if "pdf_vectorstore" in st.session_state:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("❓ Ask Questions About the Document")
        
        user_question = st.text_input("Enter your question:", placeholder="What does section 2 discuss?", key="pdf_qa_query")
        
        if st.button("🔍 Search & Answer", key="btn-search-pdf"):
            if not user_question.strip():
                st.warning("Please enter a question.")
            else:
                with st.spinner("Searching document database and generating answer..."):
                    vectorstore = st.session_state["pdf_vectorstore"]
                    
                    # 1. Similarity Search
                    try:
                        matched_docs = vectorstore.similarity_search(user_question, k=4)
                        context = "\n\n".join([doc.page_content for doc in matched_docs])
                    except Exception as e:
                        st.error(f"Failed to query vector database: {e}")
                        st.markdown('</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        return
                    
                    # 2. Call LLM constrained to Context
                    system_instruction = """You are a precise academic QA assistant. Answer the user's question using ONLY the provided text context extracted from a PDF.
                    Rules:
                    1. Answer must be based strictly on the context.
                    2. If the answer cannot be found in the context, respond with "I cannot find the answer in the provided document." Do not guess or make up facts.
                    3. Cite specific numbers or key facts when available in the context."""
                    
                    prompt = f"""
                    Here is the extracted context from the PDF document:
                    ---
                    {context}
                    ---
                    
                    Question:
                    {user_question}
                    """
                    
                    try:
                        answer = get_llm_response(prompt, system_instruction=system_instruction)
                        
                        st.markdown("##### 📝 Answer:")
                        st.write(answer)
                        
                        # Show matched sources in an expander
                        with st.expander("👁️ View Matching Sources (Retrieved Document Chunks)"):
                            for i, doc in enumerate(matched_docs):
                                st.markdown(f"**Chunk {i+1}:**")
                                st.code(doc.page_content, language="markdown")
                                st.write("---")
                                
                    except Exception as e:
                        st.error(f"Error answering question: {e}")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Please upload a PDF document to begin the vector indexing workflow.")

    st.markdown('</div>', unsafe_allow_html=True)
