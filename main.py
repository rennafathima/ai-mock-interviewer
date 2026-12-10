from fastapi import FastAPI, UploadFile, File, Form
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai
from google.genai import types
import json
import os
import io

# 1. Load your secret GEMINI_API_KEY from the .env file
load_dotenv()

# 2. Connect to Google Gemini using that key
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello Rennuu! Your AI Mock Interviewer server is ALIVE!"}

@app.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    pdf_bytes = await file.read()
    pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
    extracted_text = ""
    for page in pdf_reader.pages:
        extracted_text += page.extract_text() or ""
    return {
        "filename": file.filename,
        "total_pages": len(pdf_reader.pages),
        "resume_text": extracted_text.strip()
    }

@app.post("/analyze-resume")
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):
    # Step A: Extract text from the uploaded PDF resume
    pdf_bytes = await file.read()
    pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
    resume_text = ""
    for page in pdf_reader.pages:
        resume_text += page.extract_text() or ""

    # Step B: Write clear instructions (the prompt) for Gemini
    prompt = f"""
    You are an expert technical recruiter evaluating a candidate's resume against a job description.

    RESUME TEXT:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}

    Analyze how well the resume matches the job description and return ONLY a JSON object with these exact keys:
    - "match_score": an integer from 0 to 100
    - "matched_skills": a list of strings (skills found in both the resume and job description)
    - "missing_skills": a list of strings (important skills in the job description missing from the resume)
    - "improvement_tips": a list of 3 short, actionable tips to improve this resume for this specific role
    """

    # Step C: Send to Gemini and force a clean JSON response
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        # Convert Gemini's JSON text string into a real Python dictionary
        analysis_result = json.loads(response.text)
        return {
            "filename": file.filename,
            "analysis": analysis_result
        }
    except Exception as e:
        return {"error_details": str(e)}