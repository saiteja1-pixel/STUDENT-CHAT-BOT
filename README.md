# 🤖 Student Chat Bot

A single, professional, and visually stunning Streamlit application containing six powerful modules tailored for student success, learning, and academic productivity.

---

## 🌟 Key Features

1. **📝 Notes Summarizer**:
   - Paste notes or upload PDF/TXT documents.
   - Generates a Short Summary, key bullet points, and definitions of terms.
   - Built-in Browser Text-to-Speech (TTS) reader.
   - Plain text downloader.

2. **📄 PDF Q&A**:
   - Extract text from PDFs, split into semantic chunks, and build local vector search indexes using FAISS.
   - **Dual Embeddings**: Toggle between high-performance API embeddings (Gemini/OpenAI) and local CPU embeddings (SentenceTransformers) to balance latency and offline capability.
   - Dynamic context injection ensures the AI only answers using text extracted from the PDF, rendering source chunks for verification.

3. **❓ Interactive Quiz Generator**:
   - Generate MCQs, True/False, or Fill-in-the-blank questions from text inputs or PDFs.
   - Quiz parameters: custom count, type selection, and difficulty.
   - **Interactive Grading**: Interactive selection widgets grade responses instantly with color-coded success/error feedback, scoring, and questions download.

4. **💻 Smart Coding Helper**:
   - Formulated for Python, Java, C++, and JavaScript.
   - Features: Code Explanation, Debugging, Generation, and Performance Optimization.
   - **Local Syntax Validator**: Integrates a client-side syntax parse utilizing Python's `ast` package to spot compiler syntax errors before hitting the APIs.

5. **📋 ATS Resume Analyzer**:
   - Upload PDF resumes and compare them against target job descriptions.
   - Displays a custom matching ATS score using a Plotly gauge indicator chart.
   - Visual checklist of Strengths vs Missing skills, along with optimization suggestions.

6. **🔍 AI Research Assistant**:
   - Input a research topic.
   - Generates structured, comprehensive academic reports (Overview, Key Concepts, Recent Trends, Research Questions, Future Scope, References).
   - Generates References formatted in standard APA citation style.
   - **Export reports**: Convert report structures into styled MS Word files (.docx) with the click of a button.

---

## 🛠️ Tech Stack & Dependencies

- **Frontend**: Streamlit, Custom CSS Injection (Glassmorphism, animations)
- **Backend / LLM Interfaces**: Python, LangChain, FAISS (vector index store), Sentence-Transformers, Google Generative AI, OpenAI SDK
- **Data & Parsing**: PyPDF, python-docx (MS Word exports), pandas, Plotly (dynamic charts)

---

## 🚀 Getting Started

### 1. Clone or Move to Workspace
Ensure files are located in your workspace directory:
```
AI_Assistant/
├── app.py
├── modules/
│   ├── summarizer.py
│   ├── pdf_qa.py
│   ├── quiz_generator.py
│   ├── coding_helper.py
│   ├── resume_analyzer.py
│   └── research_assistant.py
├── utils/
│   ├── llm_factory.py
│   └── ui_helper.py
├── requirements.txt
└── README.md
```

### 2. Install Dependencies
Run python pip to install the required packages:
```bash
pip install -r requirements.txt
```

### 2.1 Set up OAuth Credentials (Optional but required for Google/GitHub login)
1. Create a Google OAuth 2.0 Client ID in the Google Cloud Console.
   - Application type: Web application
   - Authorized redirect URI: `http://localhost:8501/`
   - Set these environment variables:
     - `GOOGLE_CLIENT_ID`
     - `GOOGLE_CLIENT_SECRET`

2. Create a GitHub OAuth App in GitHub Developer Settings.
   - Homepage URL: `http://localhost:8501/`
   - Authorization callback URL: `http://localhost:8501/`
   - Set these environment variables:
     - `GITHUB_CLIENT_ID`
     - `GITHUB_CLIENT_SECRET`

3. On Windows PowerShell, set them for the current session:
```powershell
$env:GOOGLE_CLIENT_ID = "your-google-client-id"
$env:GOOGLE_CLIENT_SECRET = "your-google-client-secret"
$env:GITHUB_CLIENT_ID = "your-github-client-id"
$env:GITHUB_CLIENT_SECRET = "your-github-client-secret"
```

4. On macOS/Linux bash:
```bash
export GOOGLE_CLIENT_ID="your-google-client-id"
export GOOGLE_CLIENT_SECRET="your-google-client-secret"
export GITHUB_CLIENT_ID="your-github-client-id"
export GITHUB_CLIENT_SECRET="your-github-client-secret"
```

### 3. Run the App
Start the Streamlit local developer server:
```bash
streamlit run app.py
```

---

## 🔑 AI Key Setup

You can use either **Google Gemini API** (recommended, has a generous free tier) or **OpenAI API**.

1. **Google Gemini**: Get a free API key from [Google AI Studio](https://aistudio.google.com/).
2. **OpenAI**: Create an API key from the OpenAI Platform Dashboard.
3. Paste the key in the settings sidebar inside the app to unlock all functionalities.
