# 🚀 AI Skill Gap Analyzer

An intelligent AI-powered system that analyzes a candidate's resume against a job description to identify skill gaps, evaluate readiness, and generate a personalized career improvement roadmap.


## 📌 Problem Statement

Students and job seekers often struggle to understand:

* What skills they currently have
* What skills are required for a specific job
* What exactly they are missing

This leads to poor preparation and missed opportunities.


## 🎯 Objective

Build an AI system that:

* Analyzes user profile (resume)
* Compares with industry/job requirements
* Identifies missing skills (Skill Gap)
* Generates actionable recommendations
* Tracks progress toward job readiness

## 🧠 Key Features

### 🔹 1. Profile Analysis

* Upload Resume (PDF)
* Extract:

  * Skills
  * Education
  * Achievements
  * Interests


### 🔹 2. Job Description Analysis (Admin Input)

* Input Job Description manually
* Extract:

  * Required Skills
  * Education Requirements
  * Domain Expectations


### 🔹 3. Skill Gap Detection

* Match user skills vs required skills
* Identify:

  * ✅ Matched Skills
  * ❌ Missing Skills
  * Calculate Match Score


### 🔹 4. Advanced Scoring System

* Skill Score (70%)
* Education Score (30%)
* Achievement Bonus (+15)


### 🔹 5. Progress Tracker 📈

* Skill completion percentage
* Current vs required skills
* Next milestone recommendation
* Level classification (Beginner / Intermediate / Advanced)


### 🔹 6. AI-Powered Recommendations 🤖

* Personalized learning roadmap
* Recommended courses
* Real-world project suggestions
* Resume optimization tips


### 🔹 7. Interest Alignment Analysis

* Checks if user interests match job role
* Provides alignment insights


## 🏗️ System Architecture

```
Resume Upload → Text Extraction → Profile Extraction  
→ JD Analysis → Skill Normalization → Matching Engine  
→ Gap Analysis → AI Recommendation → UI Dashboard
```


## ⚙️ Tech Stack

### 🔹 Backend

* Python
* Flask
* LangGraph
* LangChain

### 🔹 AI / NLP

* Google Gemini (LLM)
* Pydantic (Structured Output)
* Prompt Engineering

### 🔹 Data Processing

* PyMuPDF / PDF Loader
* JSON Processing

### 🔹 Frontend

* HTML / CSS
* Flask Templates (Jinja2)


## 🔄 Workflow (LangGraph Pipeline)

1. Input Validation
2. Resume Parsing
3. User Profile Extraction
4. Job Description Analysis
5. Skill Normalization
6. Matching Engine
7. Gap Context Builder
8. AI Recommendation Generator
9. Output Validation
10. Final Response Formatting


## 📊 Sample Output

```json
{
  "overall_score": 79,
  "progress": "56%",
  "matched_skills": ["Python", "TensorFlow"],
  "missing_skills": ["Machine Learning"],
  "next_step": "Learn Machine Learning"
}
```


## 🚀 How to Run

### 1. Clone Repository

```bash
git clone https://github.com/your-username/skill-gap-analyzer.git
cd skill-gap-analyzer
```

### 2. Create Virtual Environment

```bash
python -m venv myenv
myenv\\Scripts\\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set API Key

```bash
export GOOGLE_API_KEY=your_api_key
```

### 5. Run Application

```bash
python app.py
```


## 🧪 Example Use Case

1. Upload Resume
2. Paste Job Description
3. Click Analyze
4. View:

   * Match Score
   * Skill Gap
   * Roadmap
   * Projects
   * Progress Tracker


## 🏆 Evaluation Criteria Covered

✔ Insight Accuracy
✔ Practical Relevance
✔ UI/UX Design
✔ Innovation (AI + LangGraph + Structured Output)


## 💡 Future Improvements

* GitHub Profile Analysis
* LinkedIn Integration
* Real-time Job API
* Skill Visualization Charts
* Multi-language support


## 👨‍💻 Author

**Manav Dhaye**
AI/ML Engineer
📍 Maharashtra, India


## ⭐ Conclusion

This project bridges the gap between **student skills and industry requirements** using AI, making career planning smarter, faster, and personalized.


## 🔥 “From confusion to clarity — powered by AI.”
