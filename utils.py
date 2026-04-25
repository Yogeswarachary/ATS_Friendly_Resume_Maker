import os
import io
import re
import pypdf
import docx
from groq import Groq
import json

def extract_text_from_pdf(uploaded_file):
    """It helps in extracting text from pdf"""
    reader = pypdf.PdfReader(uploaded_file)
    text = ""
    for page in range(len(reader.pages)):
        text += reader.pages[page].extract_text()
    return text

def extract_text_from_docx(uploaded_file):
    """It helps in extracting text from docx"""
    doc = docx.Document(uploaded_file)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

def get_groq_response(input_prompt, api_key, model_name):
    """Interacts with Groq API"""
    client = Groq(api_key=api_key)
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": input_prompt,
            }
        ],
        model=model_name,
    )
    return chat_completion.choices[0].message.content

def calculate_ats_score(resume_text, jd_text, api_key, model_name):
    """
    Uses LLM to evaluate the resume against the JD and provide a score.
    Returns: JSON string with 'score' and 'missing_keywords'
    """
    prompt = f"""
    You are an expert Application Tracking System (ATS) with deep knowledge of tech and non-tech fields. 
    Your task is to evaluate the resume against the provided job description. 
    Give me the percentage match (ATS Score) out of 100.
    Also, list missing keywords and provide a final evaluation.

    resume: {resume_text}
    description: {jd_text}

    I want the response in a single JSON string structure like this:
    {{
        "JD Match": "85%",
        "MissingKeywords": ["keyword1", "keyword2"],
        "Profile Summary": "concise summary"
    }}
    """
    return get_groq_response(prompt, api_key, model_name)

def generate_optimized_resume_content(resume_text, jd_text, api_key, model_name):
    """
    Asks LLM to rewrite the resume to target the JD for a high ATS score.
    """
    prompt = f"""
    You are an expert Resume Writer and ATS Specialist.
    Your task is to rewrite the provided resume content to perfectly match the job description.
    The goal is to achieve an ATS score above 95.

    Rules:
    1. Keep the original truthful information but rephrase it to align with JD keywords.
    2. Add a strong objective/summary.
    3. Ensure cleaner formatting and professional tone.
    4. Do not invent false experiences, but highlight relevant ones.
    5. Output the resume in proper Word format with headings, bullet lists, and clear sections.
    6. Must follow the high ATS optimization techniques, and the New generated resume word file must have to atleast of 95+ ATS score.
    7. Do not exceed the resume content more than 2 pages.

    Resume Content: {resume_text}
    Job Description: {jd_text}

    Output the full resume content as word document format only.
    """
    return get_groq_response(prompt, api_key, model_name)

def create_docx(text, filename="Optimized_Resume.docx"):
    """
    Generate a DOCX file from the provided text.
    """
    def add_word_paragraph(document, line):
        stripped = line.strip()
        if not stripped:
            document.add_paragraph()
            return

        if stripped.startswith('# '):
            paragraph = document.add_paragraph(stripped[2:].strip(), style='Heading 1')
        elif stripped.startswith('## '):
            paragraph = document.add_paragraph(stripped[3:].strip(), style='Heading 2')
        elif stripped.startswith('### '):
            paragraph = document.add_paragraph(stripped[4:].strip(), style='Heading 3')
        elif stripped.startswith(('- ', '* ')):
            paragraph = document.add_paragraph(stripped[2:].strip(), style='List Bullet')
        elif re.match(r'^\d+\.\s+', stripped):
            paragraph = document.add_paragraph(re.sub(r'^\d+\.\s+', '', stripped), style='List Number')
        else:
            paragraph = document.add_paragraph(stripped)
        return paragraph

    doc = docx.Document()
    for line in text.splitlines():
        add_word_paragraph(doc, line)

    bio = io.BytesIO()
    doc.save(bio)
    return bio.getvalue()
