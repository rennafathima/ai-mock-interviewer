from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai
from google.genai import types
import json
import os
import io

from schemas import (
    AnalyzeResumeResponse,
    GenerateQuestionsResponse,
    EvaluateAnswerRequest,
    EvaluateAnswerResponse,
)

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="AI Mock Interviewer API")

# Allow HTML/CSS/JS frontend pages to call this FastAPI backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_pdf_text(pdf_bytes: bytes) -> str:
    pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
    extracted_text = ""
    for page in pdf_reader.pages:
        extracted_text += page.extract_text() or ""
    cleaned = extracted_text.strip()
    if not cleaned:
        raise HTTPException(status_code=400, detail="Could not extract text from the uploaded PDF.")
    return cleaned


@app.get("/")
def home():
    return {"message": "Hello Rennuu! Your AI Mock Interviewer server is ALIVE!"}


@app.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    pdf_bytes = await file.read()
    pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
    resume_text = extract_pdf_text(pdf_bytes)
    return {
        "filename": file.filename,
        "total_pages": len(pdf_reader.pages),
        "resume_text": resume_text,
    }


@app.post("/analyze-resume", response_model=AnalyzeResumeResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...),
):
    pdf_bytes = await file.read()
    resume_text = extract_pdf_text(pdf_bytes)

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

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )
        analysis_result = json.loads(response.text)
        return {
            "filename": file.filename,
            "analysis": analysis_result,
        }
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")


@app.post("/generate-questions", response_model=GenerateQuestionsResponse)
async def generate_questions(
    file: UploadFile = File(...),
    job_description: str = Form(...),
):
    pdf_bytes = await file.read()
    resume_text = extract_pdf_text(pdf_bytes)

    prompt = f"""
    You are a senior technical interviewer conducting a mock interview for an internship/junior software role.

    CANDIDATE RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}

    Generate 5 realistic interview questions tailored specifically to this candidate's resume projects, skills, and the job requirements.
    Include 3 technical questions, 1 problem-solving/scenario question, and 1 behavioral question.

    Return ONLY a valid JSON object with this exact key:
    - "questions": a list of 5 objects, where each object has:
        - "id": integer (1 to 5)
        - "type": string ("Technical", "Scenario", or "Behavioral")
        - "question": string (the interview question)
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )
        questions_data = json.loads(response.text)
        return {
            "filename": file.filename,
            "interview_questions": questions_data["questions"],
        }
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")


@app.post("/evaluate-answer", response_model=EvaluateAnswerResponse)
async def evaluate_answer(payload: EvaluateAnswerRequest):
    prompt = f"""
    You are an encouraging yet honest technical interviewer evaluating a candidate's answer.

    JOB DESCRIPTION CONTEXT:
    {payload.job_description}

    INTERVIEW QUESTION:
    {payload.question}

    CANDIDATE'S ANSWER:
    {payload.user_answer}

    Evaluate the candidate's answer and return ONLY a valid JSON object with these exact keys:
    - "score": an integer from 0 to 10
    - "strengths": a string explaining what the candidate did well
    - "improvements": a string explaining what was missing or could be sharper
    - "sample_strong_answer": a concise, high-scoring example answer (3-5 sentences)
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )
        evaluation_data = json.loads(response.text)
        return {"evaluation": evaluation_data}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")