import os
import json
from typing import TypedDict, List, Dict, Any, Optional
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import PyPDFLoader
from langgraph.graph import StateGraph, END

# ==========================================
# 0. INITIALIZE LLM 
# ==========================================
# 🚨 Keep your API key safe! Use environment variables in production.

# ==========================================
# 1. GRAPH STATE
# ==========================================
llm= ChatGoogleGenerativeAI(model="gemini-2.5-flash")

class GraphState(TypedDict):
    resume_source: str
    jd_text: str
    resume_text: str
    
    raw_user_profile: dict 
    raw_jd_profile: dict
    
    norm_resume_skills: List[str]
    norm_jd_skills: List[str]
    
    matched_skills: List[str]
    missing_skills: List[str]
    
    skill_score: float
    education_score: float
    achievement_bonus: float
    total_match_score: int
    education_gap: str
    
    # 🔥 NEW: Features for the Hackathon UI
    confidence_score: float
    progress_data: Dict[str, Any]
    interest_alignment: str
    
    gap_context: str
    learning_path: List[str]
    courses: List[str]
    projects: List[str]
    resume_tips: List[str]
    is_valid: bool
    final_response: Dict[str, Any]

# ==========================================
# 2. PYDANTIC SCHEMAS
# ==========================================
class EducationData(BaseModel):
    degree_level: str = Field(description="The level of education (e.g., High School, Diploma, Bachelors, Masters, PhD, Any Postgraduate).")
    field_of_study: str = Field(description="The major or specialization (e.g., Computer Science, Data Science).")
    score: Optional[str] = Field(description="The CGPA, percentage, or grade achieved.")

class AchievementData(BaseModel):
    hackathons: List[str] = Field(description="Any hackathons, datathons, or coding competitions participated in or won.")
    competitive_coding: List[str] = Field(description="Metrics from platforms like LeetCode, HackerRank, etc.")
    certifications: List[str] = Field(description="Professional certifications or courses completed.")

class ComprehensiveProfile(BaseModel):
    skills: List[str] = Field(description="List of technical and soft skills.")
    education: List[EducationData] = Field(description="List of educational qualifications.")
    achievements: AchievementData = Field(description="List of competitive achievements and certifications.")
    # 🔥 NEW: Extracting Interests
    interests: List[str] = Field(description="The user's stated career interests, research areas, or target domains (e.g., 'Quantum Computing', 'Generative AI').")

class NormalizedSkills(BaseModel):
    normalized_list: List[str] = Field(description="A clean, standardized, lowercase list of industry-standard tech skills.")

class ActionPlan(BaseModel):
    learning_path: List[str] = Field(description="Step-by-step roadmap to learn the missing skills.")
    courses: List[str] = Field(description="Specific course suggestions to bridge the gap.")
    projects: List[str] = Field(description="1-2 highly relevant project ideas that combine the missing skills.")
    resume_tips: List[str] = Field(description="Tips on how to rewrite the resume to better highlight the matched skills.")
    # 🔥 NEW: LLM analyzes the alignment
    interest_alignment: str = Field(description="A short sentence evaluating how well the candidate's stated interests align with the job role (e.g., 'High: AI projects strongly match the Generative AI role').")

# ==========================================
# 3. GRAPH NODES
# ==========================================
def input_validation_node(state: GraphState):
    print("🟢 [1] Validating Inputs...")
    if not state.get("resume_source") or not state.get("jd_text"):
        raise ValueError("Missing critical inputs: Resume or JD text is empty.")
    return state

def resume_parser_node(state: GraphState):
    print("📄 [2] Parsing Resume...")
    source = state["resume_source"]
    if source.lower().endswith('.pdf'):
        if not os.path.exists(source):
            raise FileNotFoundError(f"Cannot find PDF: {source}")
        loader = PyPDFLoader(source)
        pages = loader.load()
        text = "\n".join([page.page_content for page in pages])
    else:
        text = source 
    return {"resume_text": text}

def extract_user_profile_node(state: GraphState):
    print("🔍 [3] Extracting Comprehensive User Profile (including interests)...")
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert technical recruiter. Extract the candidate's skills, education, achievements, and career interests from the resume."),
        ("human", "{text}")
    ])
    chain = prompt | llm.with_structured_output(ComprehensiveProfile)
    result = chain.invoke({"text": state["resume_text"]})
    return {"raw_user_profile": result.dict()}

def extract_jd_profile_node(state: GraphState):
    print("🎯 [4] Extracting Comprehensive JD Profile...")
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert technical recruiter. Extract the required skills, minimum education requirements, and any preferred achievements from this job description."),
        ("human", "{text}")
    ])
    chain = prompt | llm.with_structured_output(ComprehensiveProfile)
    result = chain.invoke({"text": state["jd_text"]})
    return {"raw_jd_profile": result.dict()}

def skill_normalization_node(state: GraphState):
    print("⚡ [5] Normalizing Skills...")
    raw_res_skills = state["raw_user_profile"].get("skills", [])
    raw_jd_skills = state["raw_jd_profile"].get("skills", [])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Normalize these tech skills to standard, lowercase industry names. Group synonyms."),
        ("human", "Skills: {skills}")
    ])
    chain = prompt | llm.with_structured_output(NormalizedSkills)
    resume_norm = chain.invoke({"skills": ", ".join(raw_res_skills)})
    jd_norm = chain.invoke({"skills": ", ".join(raw_jd_skills)})
    return {
        "norm_resume_skills": resume_norm.normalized_list,
        "norm_jd_skills": jd_norm.normalized_list
    }

def match_engine_node(state: GraphState):
    print("⚙️  [6] Running Advanced Match Engine & Confidence Score...")
    
    resume_set = set(state["norm_resume_skills"])
    jd_set = set(state["norm_jd_skills"])
    matched = list(jd_set.intersection(resume_set))
    missing = list(jd_set.difference(resume_set))
    
    skill_percentage = 0 if len(jd_set) == 0 else (len(matched) / len(jd_set))
    skill_score = skill_percentage * 70  
    
    degree_ranks = {
        "high school": 1, "diploma": 2, "bachelors": 3, "undergraduate": 3,
        "postgraduate": 4, "masters": 4, "any postgraduate": 4, "phd": 5
    }
    
    user_ed = state["raw_user_profile"].get("education", [])
    jd_ed = state["raw_jd_profile"].get("education", [])
    
    user_max_rank = max([degree_ranks.get(ed["degree_level"].lower(), 0) for ed in user_ed], default=0)
    jd_req_rank = degree_ranks.get(jd_ed[0]["degree_level"].lower(), 0) if jd_ed else 0
    
    education_score = 30
    education_gap = "None"
    if jd_req_rank > user_max_rank:
        education_score = 10 
        education_gap = f"JD Requires '{jd_req_rank}', Candidate has '{user_max_rank}'"
        
    bonus = 0
    user_achievements = state["raw_user_profile"].get("achievements", {})
    if len(user_achievements.get("hackathons", [])) > 0: bonus += 5
    if len(user_achievements.get("competitive_coding", [])) > 0: bonus += 5
    if len(user_achievements.get("certifications", [])) > 0: bonus += 5
        
    total_score = min(100, int(skill_score + education_score + bonus))
    
    # 🔥 NEW: Calculate a dynamic confidence score based on extraction volume
    # A realistic heuristic: more skills and education extracted = higher confidence in the parsing
    confidence = min(0.99, round(0.80 + (len(user_ed) * 0.02) + (len(resume_set) * 0.005), 2))
    
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "skill_score": round(skill_score, 1),
        "education_score": education_score,
        "achievement_bonus": bonus,
        "total_match_score": total_score,
        "education_gap": education_gap,
        "confidence_score": confidence
    }

# 🔥 NEW: Progress Tracker Node
def progress_tracker_node(state: GraphState):
    print("📈 [7] Calculating Progress Tracker...")
    
    matched = state.get("matched_skills", [])
    required = state.get("norm_jd_skills", [])
    missing = state.get("missing_skills", [])
    
    current_count = len(matched)
    required_count = len(required)
    
    completion = 0
    if required_count > 0:
        completion = int((current_count / required_count) * 100)
    
    if completion < 40:
        level = "Beginner"
    elif completion < 70:
        level = "Intermediate"
    else:
        level = "Advanced"
    
    next_milestone = missing[0].capitalize() if missing else "All skills covered 🎉"
    
    progress = {
        "current_skills_count": current_count,
        "required_skills_count": required_count,
        "completion_percentage": completion,
        "next_milestone": f"Learn {next_milestone}" if missing else next_milestone,
        "level": level
    }
    
    return {"progress_data": progress}

def gap_context_builder_node(state: GraphState):
    print("🧱 [8] Building Gap Context...")
    interests = state["raw_user_profile"].get("interests", [])
    
    context = (
        f"Total Match Score: {state['total_match_score']}%\n"
        f"Education Gap Detected: {state['education_gap']}\n"
        f"Missing Skills to learn: {', '.join(state['missing_skills'])}\n"
        f"Candidate Stated Interests: {', '.join(interests)}\n"
        f"Original Job Description: {state['jd_text']}"
    )
    return {"gap_context": context}

def llm_structured_generation_node(state: GraphState):
    print("🔥 [9] Generating Action Plan & Interest Alignment (Strict JSON)...")
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an elite Career Coach and AI Engineer. Analyze the gap context, generate a learning plan, and provide a 1-sentence evaluation of how well the candidate's stated interests align with the target job."),
        ("human", "{context}")
    ])
    chain = prompt | llm.with_structured_output(ActionPlan)
    result = chain.invoke({"context": state["gap_context"]})
    return {
        "learning_path": result.learning_path,
        "courses": result.courses,
        "projects": result.projects,
        "resume_tips": result.resume_tips,
        "interest_alignment": result.interest_alignment # 🔥 NEW
    }

def output_validation_node(state: GraphState):
    print("✅ [10] Validating Output Structure...")
    is_valid = len(state.get("learning_path", [])) > 0
    return {"is_valid": is_valid}

def final_response_formatter_node(state: GraphState):
    print("📦 [11] Formatting UI-Ready Payload...")
    
    # 🔥 NEW: Added progress_tracker and the new analytics fields directly to the output payload
    payload = {
        "analytics": {
            "overall_score": state["total_match_score"],
            "confidence_score": state["confidence_score"],
            "interest_alignment": state["interest_alignment"],
            "education_gap_flag": state["education_gap"],
            "score_breakdown": {
                "skills_score": state["skill_score"],
                "education_score": state["education_score"],
                "achievement_bonus": state["achievement_bonus"]
            }
        },
        "candidate_profile": state["raw_user_profile"],
        "progress_tracker": state.get("progress_data", {}),
        "skills_data": {
            "matched": state["matched_skills"],
            "missing": state["missing_skills"]
        },
        "actionable_insights": {
            "roadmap": state["learning_path"],
            "courses": state["courses"],
            "recommended_projects": state["projects"],
            "resume_optimization_tips": state["resume_tips"]
        },
        "status": "Success" if state["is_valid"] else "Validation Warning"
    }
    return {"final_response": payload}

# ==========================================
# 4. COMPILE GRAPH
# ==========================================
workflow = StateGraph(GraphState)

workflow.add_node("validate_input", input_validation_node)
workflow.add_node("parse_resume", resume_parser_node)
workflow.add_node("extract_user", extract_user_profile_node)
workflow.add_node("extract_jd", extract_jd_profile_node)
workflow.add_node("normalize", skill_normalization_node)
workflow.add_node("match", match_engine_node)
workflow.add_node("progress", progress_tracker_node) # 🔥 NEW NODE
workflow.add_node("build_context", gap_context_builder_node)
workflow.add_node("generate", llm_structured_generation_node)
workflow.add_node("validate_output", output_validation_node)
workflow.add_node("format", final_response_formatter_node)

workflow.set_entry_point("validate_input")
workflow.add_edge("validate_input", "parse_resume")
workflow.add_edge("parse_resume", "extract_user")
workflow.add_edge("extract_user", "extract_jd")
workflow.add_edge("extract_jd", "normalize")
workflow.add_edge("normalize", "match")
workflow.add_edge("match", "progress") # 🔥 NEW WIRING
workflow.add_edge("progress", "build_context") # 🔥 NEW WIRING
workflow.add_edge("build_context", "generate")
workflow.add_edge("generate", "validate_output")
workflow.add_edge("validate_output", "format")
workflow.add_edge("format", END)

skill_gap_analyser_workflow = workflow.compile()