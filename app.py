import streamlit as st
import os
from dotenv import load_dotenv
import json
from utils import extract_text_from_pdf, extract_text_from_docx, calculate_ats_score, generate_optimized_resume_content, create_docx

# Load environment variables
load_dotenv()

# Configure page settings
st.set_page_config(
    page_title="High ATS Score Resume Maker",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State for Theme if not exists
if 'theme_choice' not in st.session_state:
    st.session_state.theme_choice = "System Default 💻"

# Custom CSS for styling and Theme Handling
# Note: Streamlit doesn't support full theme switching via code easily, 
# so we use custom CSS for specific elements to match the selected "mood".
st.markdown(f"""
    <style>
    /* Main Layout Padding */
    .main {{
        padding: 2rem;
    }}
    
    /* Button Styling */
    .stButton>button {{
        width: 100%;
        margin-top: 1rem;
        background-color: #0078d4;
        color: white;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s ease;
    }}
    .stButton>button:hover {{
        background-color: #005a9e;
        border-color: #005a9e;
    }}

    /* Score Styling */
    .success-score {{ color: #28a745; font-weight: bold; font-size: 24px; }}
    .warning-score {{ color: #ffc107; font-weight: bold; font-size: 24px; }}
    .danger-score {{ color: #dc3545; font-weight: bold; font-size: 24px; }}

    /* Custom Theme Indicator (Visual Only) */
    .theme-label {{
        font-size: 0.9rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }}
    </style>
""", unsafe_allow_html=True)

def main():
    st.title("📄 High ATS Score Resume Maker (Groq Edition)")
    st.markdown("Generate a resume with **95+ ATS Score** based on your target Job Description.")

    # Sidebar
    with st.sidebar:
        # API Key Section - Removed per user request, now uses .env only
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
             st.error("⚠️ GROQ_API_KEY not found in .env file.")
        
        st.header("Selection")
        model_options = [
            "openai/gpt-oss-120b",
            "meta-llama/llama-4-scout-17b-16e-instruct",
            "llama-3.3-70b-versatile"
        ]
        selected_model = st.selectbox("Select LLM Model", model_options)
        
        st.divider()
        
        # Theme Options with Icons
        st.write("### Appearance")
        theme_options = ["Light ☀️", "Dark 🌙", "System Default 💻"]
        
        # Horizontal selection using radio with a small trick for layout
        selected_theme = st.radio(
            "Choose Theme Mode:",
            theme_options,
            index=theme_options.index(st.session_state.theme_choice),
            label_visibility="collapsed"
        )
        
        if selected_theme != st.session_state.theme_choice:
            st.session_state.theme_choice = selected_theme
            # In a real app, you might trigger a rerun or inject different CSS here.
            # Streamlit usually handles theme via its own internal settings.
            st.toast(f"Theme set to {selected_theme}. (Note: Full app theme is controlled in Settings menu)")

    # Main Input Section
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("1. Job Description")
        jd_input = st.text_area("Paste the Job Description here", height=300, placeholder="Required skills, responsibilities, etc...")

    with col2:
        st.subheader("2. Upload Your Resume (optional)")
        st.caption("Upload an existing resume to compare and improve it. If left blank, a new resume will be generated from the Job Description.")
        uploaded_file = st.file_uploader("Upload your existing resume (PDF/DOCX)", type=["pdf", "docx"])

    # Processing Section
    if st.button("Generate High ATS Resume"):
        if not api_key:
            st.error("Please add GROQ_API_KEY to your .env file to proceed.")
            return

        if not jd_input:
            st.warning("Please enter a Job Description.")
            return

        use_uploaded_resume = uploaded_file is not None

        try:
            with st.spinner(f"Analyzing and Optimizing using {selected_model}..."):
                resume_text = ""
                if use_uploaded_resume:
                    if uploaded_file.name.endswith('.pdf'):
                        resume_text = extract_text_from_pdf(uploaded_file)
                    elif uploaded_file.name.endswith('.docx'):
                        resume_text = extract_text_from_docx(uploaded_file)
                    else:
                        st.error("Unsupported file format.")
                        return

                    ats_response = calculate_ats_score(resume_text, jd_input, api_key, selected_model)
                    ats_response_clean = ats_response.replace("```json", "").replace("```", "")
                    try:
                        ats_data = json.loads(ats_response_clean)
                    except json.JSONDecodeError:
                        st.error("Failed to parse ATS response from LLM. Raw output below:")
                        st.text(ats_response_clean)
                        return

                    st.divider()
                    st.subheader("📊 ATS Analysis Report")

                    score_str = str(ats_data.get("JD Match", "0")).replace("%", "")
                    try:
                        score = int(score_str)
                    except:
                        score = 0

                    score_color = "danger-score"
                    if score >= 90:
                        score_color = "success-score"
                    elif score >= 70:
                        score_color = "warning-score"

                    st.markdown(f"**Current ATS Score:** <span class='{score_color}'>{ats_data.get('JD Match')}</span>", unsafe_allow_html=True)

                    if "MissingKeywords" in ats_data:
                        st.write("**Missing Keywords:**")
                        st.write(", ".join(ats_data["MissingKeywords"]))

                    if "Profile Summary" in ats_data:
                        st.info(f"**Summary:** {ats_data['Profile Summary']}")

                else:
                    st.info("No resume uploaded. Generating a new resume from the provided Job Description.")

                st.divider()
                st.subheader("✨ Optimized Resume Content (High ATS Score)")
                optimized_resume = generate_optimized_resume_content(resume_text, jd_input, api_key, selected_model)
                st.code(optimized_resume, language="markdown")

                docx_file = create_docx(optimized_resume)
                st.download_button(
                    label="Download Optimized Resume (DOCX)",
                    data=docx_file,
                    file_name="Optimized_Resume.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()
