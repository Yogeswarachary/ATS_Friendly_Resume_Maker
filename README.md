# High ATS Score Resume Maker (Groq Edition)

A Streamlit‑based web app that generates or optimizes resumes to achieve **95 + ATS score** for any target job description.  
It leverages Groq’s LLMs to evaluate the current match, highlight missing keywords, and rewrite the resume in a format ready for download as a DOCX file.

---

## Key Features
- **AI‑driven ATS scoring** – instantly calculates how well a resume matches a job description.  
- **Automatic resume generation** – creates a brand‑new, keyword‑rich resume when no file is uploaded.  
- **Resume optimization** – rewrites an existing resume to boost its ATS score above 95 %.  
- **Multi‑model support** – choose from several Groq LLMs (e.g., `openai/gpt-oss-120b`, `meta-llama/llama-4-scout-17b-16e-instruct`, `llama-3.3-70b-versatile`).  
- **Theme selector** – Light, Dark, or System Default UI themes (visual indicator only).  
- **One‑click DOCX download** – the optimized resume is exported as a Word document.  
- **File format flexibility** – accepts PDF or DOCX resumes for analysis.

---

## Installation Instructions

1. **Clone the repository**  
   ```bash
   git clone https://github.com/your‑username/high-ats-resume-maker.git
   cd high-ats-resume-maker
   ```

2. **Create a virtual environment (optional but recommended)**  
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**  
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the Groq API key**  
   - Sign up at https://groq.com and obtain an API key.  
   - Create a `.env` file in the project root and add:  

     ```dotenv
     GROQ_API_KEY=your_groq_api_key_here
     ```

5. **Run the Streamlit app**  
   ```bash
   streamlit run app.py
   ```

   The app will open in your default browser (usually at `http://localhost:8501`).

---
