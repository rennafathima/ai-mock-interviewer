from fastapi import FastAPI, UploadFile, File
from pypdf import PdfReader
import io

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