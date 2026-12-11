const API_BASE_URL = window.location.origin.includes("127.0.0.1") || window.location.origin.includes("localhost")
  ? "http://127.0.0.1:8000"
  : "";

const resumeFileInput = document.getElementById("resumeFile");
const jobDescriptionInput = document.getElementById("jobDescription");
const analyzeBtn = document.getElementById("analyzeBtn");
const questionsBtn = document.getElementById("questionsBtn");
const statusMessage = document.getElementById("statusMessage");

const analysisSection = document.getElementById("analysisSection");
const matchScoreEl = document.getElementById("matchScore");
const matchedSkillsEl = document.getElementById("matchedSkills");
const missingSkillsEl = document.getElementById("missingSkills");
const improvementTipsEl = document.getElementById("improvementTips");

const interviewSection = document.getElementById("interviewSection");
const questionsContainer = document.getElementById("questionsContainer");

function getValidatedInputs() {
  const file = resumeFileInput.files[0];
  const jobDescription = jobDescriptionInput.value.trim();

  if (!file) {
    statusMessage.textContent = "Please select a PDF resume first.";
    statusMessage.style.color = "#dc2626";
    return null;
  }
  if (!jobDescription) {
    statusMessage.textContent = "Please paste a target job description.";
    statusMessage.style.color = "#dc2626";
    return null;
  }
  return { file, jobDescription };
}

function setLoading(isLoading, message = "") {
  analyzeBtn.disabled = isLoading;
  questionsBtn.disabled = isLoading;
  statusMessage.textContent = message;
  statusMessage.style.color = "#2563eb";
}

analyzeBtn.addEventListener("click", async () => {
  const inputs = getValidatedInputs();
  if (!inputs) return;

  const formData = new FormData();
  formData.append("file", inputs.file);
  formData.append("job_description", inputs.jobDescription);

  setLoading(true, "Analyzing your resume against the job description...");

  try {
    const response = await fetch(`${API_BASE_URL}/analyze-resume`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Failed to analyze resume.");
    }

    renderAnalysis(data.analysis);
    setLoading(false, "Resume analysis complete!");
  } catch (error) {
    setLoading(false);
    statusMessage.textContent = `Error: ${error.message}`;
    statusMessage.style.color = "#dc2626";
  }
});

// Display the Resume Match Report inside Section 2
function renderAnalysis(analysis) {
  matchScoreEl.textContent = `${analysis.match_score}%`;

  // Render Matched Skills badges
  matchedSkillsEl.innerHTML = "";
  analysis.matched_skills.forEach((skill) => {
    const badge = document.createElement("span");
    badge.className = "badge matched";
    badge.textContent = skill;
    matchedSkillsEl.appendChild(badge);
  });

  // Render Missing Skills badges
  missingSkillsEl.innerHTML = "";
  analysis.missing_skills.forEach((skill) => {
    const badge = document.createElement("span");
    badge.className = "badge missing";
    badge.textContent = skill;
    missingSkillsEl.appendChild(badge);
  });

  // Render Improvement Tips list
  improvementTipsEl.innerHTML = "";
  analysis.improvement_tips.forEach((tip) => {
    const li = document.createElement("li");
    li.textContent = tip;
    improvementTipsEl.appendChild(li);
  });

  analysisSection.classList.remove("hidden");
}

// 3. Handle "Generate Interview Questions" button click
questionsBtn.addEventListener("click", async () => {
  const inputs = getValidatedInputs();
  if (!inputs) return;

  const formData = new FormData();
  formData.append("file", inputs.file);
  formData.append("job_description", inputs.jobDescription);

  setLoading(true, "Generating 5 tailored interview questions...");

  try {
    const response = await fetch(`${API_BASE_URL}/generate-questions`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Failed to generate questions.");
    }

    renderQuestions(data.interview_questions, inputs.jobDescription);
    setLoading(false, "Interview questions ready! Type your answers below.");
  } catch (error) {
    setLoading(false);
    statusMessage.textContent = `Error: ${error.message}`;
    statusMessage.style.color = "#dc2626";
  }
});

// Build interactive question cards with answer boxes and grading buttons
function renderQuestions(questions, jobDescription) {
  questionsContainer.innerHTML = "";

  questions.forEach((item) => {
    const card = document.createElement("div");
    card.className = "question-card";

    card.innerHTML = `
      <span class="question-type">${item.type}</span>
      <p class="question-text">Q${item.id}. ${item.question}</p>
      <div class="form-group">
        <textarea rows="3" placeholder="Type your interview answer here..."></textarea>
      </div>
      <button class="btn primary submit-answer-btn">Submit Answer for AI Feedback</button>
      <div class="feedback-box hidden"></div>
    `;

    const answerInput = card.querySelector("textarea");
    const submitBtn = card.querySelector(".submit-answer-btn");
    const feedbackBox = card.querySelector(".feedback-box");

    submitBtn.addEventListener("click", async () => {
      const userAnswer = answerInput.value.trim();
      if (userAnswer.length < 2) {
        alert("Please type an answer before submitting!");
        return;
      }

      submitBtn.disabled = true;
      submitBtn.textContent = "Evaluating answer...";

      try {
        const response = await fetch(`${API_BASE_URL}/evaluate-answer`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: item.question,
            user_answer: userAnswer,
            job_description: jobDescription,
          }),
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.detail || "Failed to evaluate answer.");
        }

        const evalData = data.evaluation;
        feedbackBox.innerHTML = `
          <p><strong>Score:</strong> ${evalData.score} / 10</p>
          <p><strong>Strengths:</strong> ${evalData.strengths}</p>
          <p><strong>Improvements:</strong> ${evalData.improvements}</p>
          <p><strong>Sample Strong Answer:</strong> ${evalData.sample_strong_answer}</p>
        `;
        feedbackBox.classList.remove("hidden");
      } catch (error) {
        feedbackBox.innerHTML = `<p style="color:#dc2626;">Error: ${error.message}</p>`;
        feedbackBox.classList.remove("hidden");
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Submit Answer for AI Feedback";
      }
    });

    questionsContainer.appendChild(card);
  });

  interviewSection.classList.remove("hidden");
}