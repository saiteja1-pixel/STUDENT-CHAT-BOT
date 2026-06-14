import streamlit as st
import ast
from utils.llm_factory import get_llm_response

def check_python_syntax(code: str):
    """
    Tries to parse Python code using ast to catch any local syntax errors.
    Returns (True, "") if valid, or (False, error_message) if syntax error.
    """
    try:
        ast.parse(code)
        return True, "No syntax errors detected locally."
    except SyntaxError as e:
        return False, f"Syntax Error: {e.msg} at line {e.lineno}, col {e.offset}\nCode snippet: {e.text.strip() if e.text else ''}"
    except Exception as e:
        return False, str(e)

def show_coding_helper():
    st.markdown('<div class="animated-module">', unsafe_allow_html=True)
    st.markdown('<div class="gradient-text">💻 Smart Coding Helper</div>', unsafe_allow_html=True)
    st.write("Explain, debug, optimize, or generate code in multiple programming languages.")

    # Controls
    col1, col2 = st.columns(2)
    with col1:
        lang = st.selectbox("Select Language:", ["Python", "Java", "C++", "JavaScript"], key="coding_lang")
    with col2:
        task_mode = st.selectbox("Select Action:", ["Explain Code", "Debug Code", "Optimize Code", "Generate Code"], key="coding_task")

    # Inputs
    placeholder_code = ""
    if task_mode == "Explain Code" or task_mode == "Debug Code" or task_mode == "Optimize Code":
        if lang == "Python":
            placeholder_code = "for i in range(5)\n    print(i)" # Intentionally bugged (missing colon)
        else:
            placeholder_code = "// Paste code here..."
        
        user_code = st.text_area("Input Code:", height=200, value=placeholder_code, key="coding_input_code")
        prompt_suffix = f"Analyze the following {lang} code:\n\n{user_code}"
    else:
        # Generate mode
        user_prompt = st.text_area("Describe what you want the code to do:", height=150, placeholder="Example: Write a binary search function...", key="coding_input_prompt")
        prompt_suffix = f"Generate {lang} code for the following request:\n\n{user_prompt}"

    # Buttons
    if st.button("🚀 Process Code", key="btn-process-code"):
        # Precheck if python syntax check is needed
        if (task_mode in ["Explain Code", "Debug Code", "Optimize Code"]) and lang == "Python":
            is_valid, local_msg = check_python_syntax(user_code)
            if not is_valid:
                st.markdown(f'<div class="custom-alert warning-alert">⚠️ <b>Local Code Check:</b><br/>{local_msg.replace(chr(10), "<br/>")}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="custom-alert success-alert">✅ <b>Local Code Check:</b> {local_msg}</div>', unsafe_allow_html=True)

        with st.spinner("Processing with AI..."):
            # Prepare instructions
            if task_mode == "Explain Code":
                system_instruction = "You are a senior developer. Explain the provided code thoroughly. Break down the logic, list the time and space complexity (Big O notation), and explain any functions or syntax used."
                prompt = f"Explain this {lang} code:\n\n{user_code}"
            elif task_mode == "Debug Code":
                system_instruction = f"You are a programming debugger. Identify bugs or syntax errors in the provided {lang} code, explain exactly why they occur, fix the code, and provide the fully debugged code block."
                prompt = f"Debug this {lang} code:\n\n{user_code}"
            elif task_mode == "Optimize Code":
                system_instruction = f"You are a performance optimization specialist. Review the provided {lang} code, find inefficiencies (e.g. redundant loops, poor memory management, unneeded complexity), optimize it for speed/efficiency, and explain the optimization decisions made."
                prompt = f"Optimize this {lang} code:\n\n{user_code}"
            else: # Generate Code
                system_instruction = f"You are an expert software engineer. Write high-quality, well-commented, and modular {lang} code based on the user's requirements. Do not write unnecessary markdown introduction, just print the code and a brief usage guide."
                prompt = f"Write {lang} code for: {user_prompt}"

            try:
                ai_response = get_llm_response(prompt, system_instruction=system_instruction)
                st.session_state["coding_result"] = ai_response
                st.session_state["last_task"] = task_mode
                st.success("Coding Task Complete!")
            except Exception as e:
                st.error(f"Error executing coding task: {e}")

    # Output Rendering
    if "coding_result" in st.session_state:
        result = st.session_state["coding_result"]
        current_task = st.session_state.get("last_task", task_mode)
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader(f"📊 Result: {current_task}")
        
        # Display side-by-side if they pasted input code and we have a refactored code
        if current_task in ["Debug Code", "Optimize Code"]:
            st.write("Below is the analysis and code changes:")
            
            # Show response
            st.markdown(result)
        else:
            # Explain or Generate code
            st.markdown(result)
            
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
