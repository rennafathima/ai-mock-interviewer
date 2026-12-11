from pydantic import BaseModel, Field
from typing import List


class ResumeAnalysis(BaseModel):
    match_score: int = Field(..., ge=0, le=100)
    matched_skills: List[str]
    missing_skills: List[str]
    improvement_tips: List[str]


class AnalyzeResumeResponse(BaseModel):
    filename: str
    analysis: ResumeAnalysis


class InterviewQuestion(BaseModel):
    id: int
    type: str
    question: str


class GenerateQuestionsResponse(BaseModel):
    filename: str
    interview_questions: List[InterviewQuestion]


class EvaluateAnswerRequest(BaseModel):
    question: str = Field(..., min_length=5)
    user_answer: str = Field(..., min_length=2)
    job_description: str = Field(..., min_length=10)


class AnswerEvaluation(BaseModel):
    score: int = Field(..., ge=0, le=10)
    strengths: str
    improvements: str
    sample_strong_answer: str


class EvaluateAnswerResponse(BaseModel):
    evaluation: AnswerEvaluation