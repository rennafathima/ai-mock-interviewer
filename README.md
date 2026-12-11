# AI Mock Interviewer 🎯

An end-to-end full-stack AI web application that analyzes a candidate's PDF resume against a target job description, identifies skill gaps, generates tailored technical interview questions, and evaluates user answers with actionable feedback.

🔗 **Live Demo:** [https://ai-mock-interviewer-v9qi.onrender.com]*(Note: Hosted on Render's free tier—please allow ~45 seconds for cold-start wake-up on initial load.)*

---

## ✨ Key Features

- **PDF Resume Parsing:** Extracts structured text directly from uploaded `.pdf` resumes using `pypdf`.
- **Resume-to-JD Fit Analysis:** Computes an overall match score (`0–100%`) along with matched skills, missing skill gaps, and a concise recruiter summary.
- **Role-Specific Question Generation:** Generates tailored technical and behavioral interview questions grounded in both the candidate's resume and the target role.
- **Real-Time AI Answer Evaluation:** Scores submitted answers (`0–10`) and provides specific strengths, areas for improvement, and a model sample answer using structured JSON outputs.
- **Unified Full-Stack Architecture:** FastAPI serves both the REST API endpoints and the responsive dark-mode frontend from a single cloud deployment.

---

## 🛠️ Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, Pydantic (strict request/response schema validation)
- **AI & Document Processing:** Google Gemini API (`gemini-2.5-flash`), `pypdf`
- **Frontend:** Vanilla HTML5, CSS3 (custom dark dashboard UI), JavaScript (`Fetch API`)
- **Deployment & Tooling:** Render, Git, GitHub

---

## 📸 Screenshots

### Resume Fit & Skill Gap Analysis
![Resume Analysis Dashboard](assets/screenshot-analysis.png)

### Tailored Questions & AI Evaluation Feedback
![Interview Evaluation Feedback](assets/screenshot-evaluation.png)

---

## 🏗️ Project Architecture

```text
ai-mock-interviewer/
├── assets/
│   ├── screenshot-analysis.png
│   └── screenshot-evaluation.png
├── frontend/
│   ├── index.html       # Semantic UI layout
│   ├── style.css        # Dark SaaS dashboard styling & responsive grid
│   └── script.js        # Fetch API integration & dynamic DOM rendering
├── main.py              # FastAPI routes, Gemini API integration & StaticFiles mount
├── schemas.py           # Pydantic models enforcing structured JSON I/O
└── requirements.txt     # Python dependencies
```

---

## 🚀 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/rennafathima/ai-mock-interviewer.git
   cd ai-mock-interviewer
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your Gemini API key:**
   Create a `.env` file in the root directory and add:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

5. **Start the server:**
   ```bash
   uvicorn main:app --reload
   ```
   Open `[http://127.0.0.1:8000](http://127.0.0.1:8000)` in your browser.