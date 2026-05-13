import os
import re
import shutil
import random
import json
import uuid
from typing import List, Optional, Union, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import fitz  # PyMuPDF
import docx
import spacy
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
import database
from datetime import datetime
import re

# Initialize SQLite Database
database.init_db()

# ── Load NLP models once at startup ────────────────────────────────────────────
# nlp = spacy.load("en_core_web_sm")
STOP_WORDS = set(stopwords.words("english"))

app = FastAPI(title="ResumeProbe AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="../static"), name="static")

# ── Pydantic Models ─────────────────────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage]
    resume_data: Union[dict, list, Any]
    job_description: Optional[str] = None

# ── Skill & Domain Knowledge Base ──────────────────────────────────────────────
SKILLS_DB = {
    "Programming": ["python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "php", "ruby", "swift", "kotlin", "scala", "r", "matlab"],
    "Web": ["html", "css", "react", "angular", "vue", "next.js", "node.js", "express", "django", "flask", "fastapi", "spring boot", "asp.net"],
    "Data & AI": ["machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy", "data analysis", "sql", "nosql"],
    "Cloud & DevOps": ["aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins", "terraform", "ansible", "git", "github", "gitlab"],
    "Databases": ["mysql", "postgresql", "mongodb", "redis", "oracle", "sqlite", "cassandra", "elasticsearch"],
    "Soft Skills": ["leadership", "communication", "teamwork", "problem solving", "agile", "scrum", "project management", "collaboration"],
}
ALL_SKILLS = [s for group in SKILLS_DB.values() for s in group]

EDUCATION_KEYWORDS = ["bachelor", "master", "phd", "b.sc", "m.sc", "b.tech", "m.tech", "mba", "degree", "university", "college", "institute", "diploma", "computer science", "engineering", "information technology"]
JOB_TITLE_PATTERNS = re.compile(
    r'\b(software engineer|senior engineer|junior engineer|full.stack|front.?end|back.?end|data scientist|ml engineer|devops engineer|product manager|project manager|team lead|tech lead|architect|developer|analyst|intern|consultant)\b',
    re.IGNORECASE
)
EMAIL_RE = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
PHONE_RE = re.compile(r'(\+?\d[\d\s\-().]{7,}\d)')
DATE_RE  = re.compile(r'\b(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}\b|\b\d{4}\s*[-–]\s*(?:\d{4}|present|current)\b', re.IGNORECASE)

# ── Interview Question Bank ─────────────────────────────────────────────────────
INTERVIEW_QUESTIONS = {
    "python": ["Can you explain the difference between a list and a tuple in Python?", "How does Python's GIL affect multithreading?", "Explain decorators in Python with an example."],
    "javascript": ["What is the event loop in JavaScript?", "Explain the difference between `var`, `let`, and `const`.", "How does closure work in JavaScript?"],
    "react": ["What are React hooks and why were they introduced?", "Explain the virtual DOM concept in React.", "How do you manage state in a large React application?"],
    "machine learning": ["What is the bias-variance tradeoff?", "Explain how gradient descent works.", "How do you handle overfitting in a model?"],
    "sql": ["What is the difference between INNER JOIN and LEFT JOIN?", "How do you optimize a slow SQL query?", "Explain database normalization and its forms."],
    "docker": ["What is the difference between a Docker image and container?", "How do you use Docker Compose?", "How do you handle secrets in Docker?"],
    "leadership": ["Describe a situation where you led a team through a challenge.", "How do you handle conflicts within your team?", "How do you prioritize tasks when managing multiple projects?"],
    "general": [
        "Tell me about yourself and your background.",
        "What is your greatest professional strength?",
        "Describe a challenging project and how you overcame obstacles.",
        "Where do you see yourself in 5 years?",
        "Why are you interested in this role?",
        "How do you handle tight deadlines and pressure?",
        "What motivates you professionally?",
        "Can you walk me through your most impactful project?",
    ]
}

# ── Text Extraction ─────────────────────────────────────────────────────────────
def extract_text(file_path: str, filename: str) -> str:
    text = ""
    ext = filename.lower().rsplit(".", 1)[-1]
    if ext == "pdf":
        doc = fitz.open(file_path)
        for page in doc:
            t = page.get_text()
            if t:
                text += t + "\n"
    elif ext in ("docx", "doc"):
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    return text

# ── Local NLP Resume Parser ─────────────────────────────────────────────────────
def parse_resume(text: str, filename: str, job_description: Optional[str] = None) -> dict:
    # doc_nlp = nlp(text[:100000])  # spaCy limit safeguard

    # ── Name extraction (Heuristics + NER fallback)
    candidate_name = "Unknown"
    
    # Heuristic 1: Extract from filename
    name_from_file = filename.rsplit('.', 1)[0]
    name_from_file = re.sub(r'(?i)\b(resume|cv|profile|document)\b', '', name_from_file)
    name_from_file = re.sub(r'[-_]', ' ', name_from_file).strip()
    
    if 3 <= len(name_from_file) <= 50 and not re.search(r'\d{3,}', name_from_file):
        candidate_name = name_from_file.title()

    # Heuristic 2: First real line
    if candidate_name == "Unknown":
        lines = [line.strip() for line in text.split("\n") if len(line.strip()) > 2]
        if lines:
            first_line = lines[0]
            if len(first_line.split()) <= 4 and not re.search(r'(?i)\b(resume|cv|curriculum vitae|contact|information)\b', first_line):
                candidate_name = re.sub(r'[^a-zA-Z\s\.]', '', first_line).strip().title()

    # Heuristic 3: NER fallback (Mocked)
    if candidate_name == "Unknown" or not candidate_name:
        candidate_name = "Candidate Name"
                
    if not candidate_name:
        candidate_name = "Unknown"

    # ── Contact Info
    emails = EMAIL_RE.findall(text)
    phones = PHONE_RE.findall(text)
    email = emails[0] if emails else "Not found"
    phone = phones[0].strip() if phones else "Not found"

    # ── Date of Birth & Age Calculation
    dob = "Not found"
    age = "Unknown"
    dob_match = re.search(r'(?i)(?:date of birth|dob|birth date)[\s:/-]*(\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2}|\d{1,2}\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s*\d{4})', text)
    if dob_match:
        dob = dob_match.group(1)
        # Attempt to calculate age
        try:
            # We'll extract just the year from the matched DOB to calculate age
            year_match = re.search(r'(\d{4})', dob)
            if year_match:
                birth_year = int(year_match.group(1))
                current_year = datetime.now().year
                age = str(current_year - birth_year)
        except Exception:
            pass


    # ── Education
    education_found = []
    lines = text.split("\n")
    for line in lines:
        if any(kw in line.lower() for kw in EDUCATION_KEYWORDS):
            cleaned = line.strip()
            if len(cleaned) > 5:
                education_found.append(cleaned)
    education_found = list(dict.fromkeys(education_found))[:5]

    # ── Skills detection (multi-word aware)
    text_lower = text.lower()
    found_skills = {}
    for category, skills in SKILLS_DB.items():
        matched = [s for s in skills if re.search(r'\b' + re.escape(s) + r'\b', text_lower)]
        if matched:
            found_skills[category] = matched

    flat_skills = [s for skills in found_skills.values() for s in skills]

    # ── Job Titles / Experience
    job_titles = list(dict.fromkeys(JOB_TITLE_PATTERNS.findall(text)))[:6]
    dates = DATE_RE.findall(text)[:8]

    # ── ATS Score (local heuristic)
    ats_score = 40
    ats_score += min(30, len(flat_skills) * 3)
    if email != "Not found":
        ats_score += 5
    if phone != "Not found":
        ats_score += 5
    if education_found:
        ats_score += 10
    if job_titles:
        ats_score += 10

    # ── JD Match Score
    jd_match = None
    jd_missing_skills = []
    if job_description:
        jd_lower = job_description.lower()
        jd_skills = [s for s in ALL_SKILLS if re.search(r'\b' + re.escape(s) + r'\b', jd_lower)]
        if jd_skills:
            matched_jd = [s for s in jd_skills if re.search(r'\b' + re.escape(s) + r'\b', text_lower)]
            jd_match = int((len(matched_jd) / len(jd_skills)) * 100)
            jd_missing_skills = [s for s in jd_skills if s not in matched_jd]
        ats_score = min(100, ats_score + (jd_match or 0) // 5)

    ats_score = min(100, ats_score)

    # ── Strengths
    strengths = []
    if len(flat_skills) >= 8:
        strengths.append(f"Diverse technical skill set ({len(flat_skills)} skills identified)")
    if job_titles:
        strengths.append(f"Clear professional trajectory: {', '.join(job_titles[:3])}")
    if education_found:
        strengths.append("Academic qualifications verified from document")
    if len(text.split()) > 400:
        strengths.append("Comprehensive resume with detailed descriptions")
    if "project" in text_lower or "led" in text_lower or "managed" in text_lower:
        strengths.append("Evidence of project leadership / delivery")
    if not strengths:
        strengths.append("Foundational profile present — recommend adding more details")

    # ── Red Flags
    red_flags = []
    if email == "Not found":
        red_flags.append("Missing contact email address")
    if not job_titles:
        red_flags.append("No clear job titles found — roles may be unclear")
    if len(flat_skills) < 4:
        red_flags.append("Limited technical skills detected — consider enriching skill section")
    if not education_found:
        red_flags.append("No educational qualifications detected")
    if jd_missing_skills:
        red_flags.append(f"Skills required by JD but not found: {', '.join(jd_missing_skills[:4])}")
    if not red_flags:
        red_flags.append("No significant red flags identified")

    # ── Summary (generated locally by template)
    skill_summary = ", ".join(flat_skills[:5]) if flat_skills else "general competencies"
    summary = (
        f"{candidate_name} is a candidate with expertise in {skill_summary}. "
        f"The resume spans approximately {len(text.split())} words with {len(job_titles)} role(s) identified. "
        f"Education records {'were' if education_found else 'were NOT'} found. "
        f"ResumeProbe analysis yields an ATS compatibility score of {ats_score}/100."
    )

    return {
        "candidate_name": candidate_name,
        "email": email,
        "phone": phone,
        "dob": dob,
        "age": age,
        "summary": summary,
        "skills": flat_skills,
        "skills_by_category": found_skills,
        "education": education_found,
        "job_titles": job_titles,
        "dates_found": dates,
        "strengths": strengths,
        "red_flags": red_flags,
        "ats_score": ats_score,
        "jd_match_score": jd_match,
        "jd_missing_skills": jd_missing_skills,
        "word_count": len(text.split()),
    }

# ── Local NLP Chat Engine ───────────────────────────────────────────────────────
def detect_intent(message: str) -> str:
    msg = message.lower()
    
    # Exact multi-word matching for greetings/specific phrases first
    if any(phrase in msg for phrase in ["hello", "hi ", "hey", "good morning", "good afternoon", "good evening", "greetings"]):
        return "greeting"
    if msg.strip() == "hi":
        return "greeting"
    if "tell me about" in msg:
        return "summary"
    if "job description" in msg:
        return "jd_match"

    tokens = set(word_tokenize(msg))

    teach_phrases = [
        "remember that", "remember", "my preference is", "i prefer", "keep in mind",
        "actually", "the answer is", "the correct answer is", "is the correct answer",
        "no, it is", "no his", "no her", "no the", "not correct", "wrong"
    ]
    if any(phrase in msg for phrase in teach_phrases):
        return "learn_fact"
    if any(w in tokens for w in ["job", "jobs", "role", "roles", "recommend", "recommendations", "opportunities", "work", "salary", "location", "place", "suitable"]):
        return "recommend_jobs"
    if any(phrase in msg for phrase in ["frustrated", "tired", "rejected", "sad", "unsuccessful", "giving up"]):
        return "emotional_support"
    if any(w in tokens for w in ["interview", "question", "questions", "ask", "probe", "assess", "quiz", "test"]):
        return "interview_questions"
    if any(w in tokens for w in ["skill", "skills", "tech", "technology", "technologies", "know", "proficient", "expertise"]):
        return "skills"
    if any(w in tokens for w in ["experience", "work", "job", "role", "roles", "position", "career", "history"]):
        return "experience"
    if any(w in tokens for w in ["education", "degree", "study", "university", "college", "qualification", "qualifications"]):
        return "education"
    if any(w in tokens for w in ["score", "ats", "rating", "rank", "match", "fit", "suitable"]):
        return "ats_score"
    if any(w in tokens for w in ["strength", "strengths", "good", "positive", "advantage", "best"]):
        return "strengths"
    if any(w in tokens for w in ["weakness", "weaknesses", "gap", "gaps", "flag", "flags", "concern", "problem", "issue", "missing"]):
        return "red_flags"
    if any(w in tokens for w in ["contact", "email", "phone", "reach", "number"]):
        return "contact"
    if any(w in tokens for w in ["summary", "overview", "brief", "profile"]):
        return "summary"
    if any(w in tokens for w in ["hire", "recommend", "shortlist", "select", "reject", "decision"]):
        return "hiring_decision"
    if any(w in tokens for w in ["jd", "requirement", "requirements", "alignment"]):
        return "jd_match"
    if any(w in tokens for w in ["name", "who"]):
        return "name"
    if any(w in tokens for w in ["age", "old", "dob", "birth"]):
        return "age"
    return "unknown"

def generate_interview_questions(resume_data: dict, count: int = 5) -> List[str]:
    questions = []
    skills = resume_data.get("skills", [])
    for skill in skills:
        if skill.lower() in INTERVIEW_QUESTIONS:
            questions.extend(INTERVIEW_QUESTIONS[skill.lower()])
        if len(questions) >= count * 2:
            break
    questions.extend(INTERVIEW_QUESTIONS["general"])
    random.shuffle(questions)
    return list(dict.fromkeys(questions))[:count]

def build_chat_response(intent: str, request_message: str, resume_data: Union[dict, list, Any], job_description: Optional[str], history: List[ChatMessage]) -> str:
    # Handle multi-candidate analysis
    is_multi_candidate = isinstance(resume_data, list)
    candidates = resume_data if is_multi_candidate else [resume_data]
    
    session_id = "default_session"  # Simplified for local single-user mode

    # Save user message to log
    database.save_chat_log(session_id, "user", request_message)

    # Base context from memory
    facts = database.get_learned_facts(session_id)
    memory_context = f"\n\n*(AI Memory Note: I remember you mentioned: {', '.join(facts)})*" if facts else ""

    response_text = ""

    # 1. Handle learning a new fact globally
    if intent == "learn_fact":
        fact = request_message
        lower_msg = request_message.lower()
        teach_phrases = [
            "remember that", "remember", "my preference is", "i prefer", "keep in mind",
            "the correct answer is", "the answer is", "actually", "no, it is", "no it is",
            "no, his", "no, her", "no the"
        ]
        for phrase in teach_phrases:
            if phrase in lower_msg:
                idx = lower_msg.find(phrase)
                fact = request_message[idx + len(phrase):].strip(" :,-")
                break
        if fact:
            database.save_learned_fact(session_id, fact)
            response_text = f"Got it! I have updated my local database and will remember that: **{fact}**."
        else:
            response_text = "What would you like me to remember? Please state it clearly."
            
        database.save_chat_log(session_id, "ai", response_text)
        return response_text

    # 2. Check if we can answer from memory before falling back to defaults
    if facts and intent not in ["greeting", "summary", "contact"]:
        tokens = set(word_tokenize(request_message.lower()))
        # simple stopword removal
        tokens = {t for t in tokens if len(t) > 2 and t not in ["what", "who", "where", "how", "why", "is", "the", "are", "and", "for", "age", "salary"]}
        if tokens:
            best_fact = None
            best_score = 0
            for f in facts:
                f_tokens = set(word_tokenize(f.lower()))
                score = len(tokens.intersection(f_tokens))
                if score > best_score and score >= 1:
                    best_score = score
                    best_fact = f
            
            # If we found a good match, answer from memory
            if best_fact and ("?" in request_message or intent == "unknown"):
                response_text = f"Based on what you taught me earlier: **{best_fact}**"
                database.save_chat_log(session_id, "ai", response_text)
                return response_text
    
    # Multi-candidate specific intents
    if is_multi_candidate:
        msg_lower = request_message.lower()
        
        # Greeting for multi-candidate
        if intent == "greeting":
            names = [c.get("candidate_name", "Unknown") for c in candidates]
            response_text = (
                f"Hello! I'm ready to help you analyze these **{len(candidates)} candidate(s)**: {', '.join(names[:3])}"
                f"{' and more' if len(names) > 3 else ''}.\n\n"
                f"You can ask me to compare them, find shared skills, recommend jobs & salaries, or ask about specific details like age, strengths, or red flags."
            )
            
        elif intent == "emotional_support":
            response_text = "I sense you might be feeling overwhelmed with these resumes! Take a breath, we can go through them step-by-step. Let me know what you want to focus on first!"
        
        # Compare and rank candidates
        elif "compare" in msg_lower or "rank" in msg_lower or "best" in msg_lower:
            sorted_candidates = sorted(candidates, key=lambda x: x.get("ats_score", 0), reverse=True)
            resp = f"**Candidate Ranking (by ATS Score):**\n\n"
            for i, cand in enumerate(sorted_candidates, 1):
                name = cand.get("candidate_name", "Unknown")
                score = cand.get("ats_score", 0)
                skills = cand.get("skills", [])[:3]
                resp += f"**{i}. {name}** — ATS: {score}/100\n   Top skills: {', '.join(skills)}\n\n"
            response_text = resp
        
        # Shared skills across candidates
        elif "shared" in msg_lower or "common" in msg_lower or "overlap" in msg_lower:
            all_skills = [set(cand.get("skills", [])) for cand in candidates]
            if all_skills:
                shared = set.intersection(*all_skills) if len(all_skills) > 1 else all_skills[0]
                if shared:
                    response_text = f"**Shared skills across all candidates:**\n\n{', '.join(shared)}"
                else:
                    response_text = "No shared skills were found across the candidates."
            else:
                response_text = "No skills data available for comparison."
        
        # List all candidates
        elif "list" in msg_lower or "who" in msg_lower or "candidates" in msg_lower:
            resp = f"**{len(candidates)} Candidate(s) loaded:**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                score = cand.get("ats_score", 0)
                resp += f"• **{name}** — ATS Score: {score}/100\n"
            response_text = resp
        
        # Multi-candidate interview questions
        elif "interview" in msg_lower or "question" in msg_lower or "quiz" in msg_lower or "ask" in msg_lower:
            all_skills = list(set([s for cand in candidates for s in cand.get("skills", [])]))
            questions = []
            for skill in all_skills[:5]:
                if skill.lower() in INTERVIEW_QUESTIONS:
                    questions.extend(INTERVIEW_QUESTIONS[skill.lower()])
            questions = list(dict.fromkeys(questions))[:5]
            if not questions:
                questions = INTERVIEW_QUESTIONS["general"][:5]
            
            resp = f"**Interview questions for the candidate pool:**\n\n"
            for i, q in enumerate(questions, 1):
                resp += f"**Q{i}.** {q}\n"
            response_text = resp
        
        # Multi-candidate hiring decision
        elif "hire" in msg_lower or "decision" in msg_lower or "recommend" in msg_lower:
            sorted_candidates = sorted(candidates, key=lambda x: x.get("ats_score", 0), reverse=True)
            top = sorted_candidates[0]
            name = top.get("candidate_name", "Unknown")
            score = top.get("ats_score", 0)
            response_text = (
                f"**Recommendation:** Based on ATS scores, I recommend interviewing **{name}** first (Score: {score}/100).\n\n"
                f"**Full ranking:**\n"
            )
            for i, cand in enumerate(sorted_candidates, 1):
                n = cand.get("candidate_name", "Unknown")
                s = cand.get("ats_score", 0)
                response_text += f"{i}. {n} — {s}/100\n"
        
        # Skills for multi-candidate
        elif intent == "skills":
            resp = f"**Skills for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                skills = cand.get("skills", [])
                resp += f"**{name}:** {', '.join(skills) if skills else 'No skills detected'}\n\n"
            response_text = resp
        
        # Experience for multi-candidate
        elif intent == "experience":
            resp = f"**Experience for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                titles = cand.get("job_titles", [])
                resp += f"**{name}:** {', '.join(titles) if titles else 'No job titles detected'}\n\n"
            response_text = resp
        
        # Education for multi-candidate
        elif intent == "education":
            resp = f"**Education for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                edu = cand.get("education", [])
                resp += f"**{name}:**\n"
                for e in edu[:3]:
                    resp += f"  • {e}\n"
                resp += "\n"
            response_text = resp
        
        # ATS score for multi-candidate
        elif intent == "ats_score":
            resp = f"**ATS Scores for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                score = cand.get("ats_score", 0)
                jd_match = cand.get("jd_match_score")
                grade = "Excellent" if score >= 80 else ("Good" if score >= 60 else ("Moderate" if score >= 45 else "Needs Improvement"))
                resp += f"**{name}:** {score}/100 ({grade})"
                if jd_match:
                    resp += f" | JD Match: {jd_match}%"
                resp += "\n\n"
            response_text = resp
        
        # Strengths for multi-candidate
        elif intent == "strengths":
            resp = f"**Strengths for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                strengths = cand.get("strengths", [])
                resp += f"**{name}:**\n"
                for s in strengths:
                    resp += f"  ✅ {s}\n"
                resp += "\n"
            response_text = resp
        
        # Red flags for multi-candidate
        elif intent == "red_flags":
            resp = f"**Red Flags for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                flags = cand.get("red_flags", [])
                resp += f"**{name}:**\n"
                for f in flags:
                    resp += f"  ⚠️ {f}\n"
                resp += "\n"
            response_text = resp
        
        # Summary for multi-candidate
        elif intent == "summary":
            resp = f"**Summary for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                summary = cand.get("summary", "No summary available")
                resp += f"**{name}:**\n{summary}\n\n"
            response_text = resp
        
        # Contact for multi-candidate
        elif intent == "contact":
            resp = f"**Contact information for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                email = cand.get("email", "Not found")
                phone = cand.get("phone", "Not found")
                resp += f"**{name}:**\n  📧 {email}\n  📞 {phone}\n\n"
            response_text = resp
            
        # Age for multi-candidate
        elif intent == "age":
            resp = f"**Age details for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                age = cand.get("age", "Unknown")
                dob = cand.get("dob", "Not found")
                if age == "Unknown":
                    resp += f"**{name}:** Age could not be calculated (DOB: {dob})\n\n"
                else:
                    resp += f"**{name}:** {age} years old (DOB: {dob})\n\n"
            response_text = resp

        # Name for multi-candidate
        elif intent == "name":
            resp = f"**Names of all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                resp += f"• **{name}**\n"
            response_text = resp

        # Recommend jobs for multi-candidate
        elif intent == "recommend_jobs":
            resp = f"**Job Recommendations for all {len(candidates)} candidate(s):**\n\n"
            for cand in candidates:
                name = cand.get("candidate_name", "Unknown")
                skills = cand.get("skills", [])
                if not skills:
                    resp += f"**{name}:** Not enough skill data to recommend specific jobs.\n\n"
                else:
                    jobs = database.search_jobs(skills)
                    if not jobs:
                        resp += f"**{name}:** No direct matches found based on skills.\n\n"
                    else:
                        resp += f"**{name}:**\n"
                        for j in jobs:
                            resp += f"  • **{j[0]}** at {j[1]}\n    📍 **Workplace:** {j[4]}\n    💰 **Expected Salary:** {j[3]}\n"
                        resp += "\n"
            response_text = resp
        
        # Default multi-candidate response
        else:
            names = [c.get("candidate_name", "Unknown") for c in candidates]
            response_text = (
                f"I'm analyzing **{len(candidates)} candidate(s)**: {', '.join(names)}.\n\n"
                f"You can ask me to:\n"
                f"• **Compare** or **rank** the candidates\n"
                f"• Find **shared skills** across candidates\n"
                f"• Generate **interview questions** for the group\n"
                f"• Make a **hiring decision**\n"
                f"• **List** all candidates with details\n"
                f"• Ask about **skills**, **experience**, **education**, **ATS score**, **strengths**, or **red flags**"
            )
    else:
        # Single candidate analysis (original logic)
        name = resume_data.get("candidate_name", "the candidate")

        if intent == "emotional_support":
            response_text = "I sense that you might be feeling a bit discouraged. Job hunting can be incredibly tough and draining, but please don't give up! Your skills are valuable, and the right opportunity is out there. Let's focus on your strengths and prepare for the next step together!"
            
        elif intent == "recommend_jobs":
            skills = resume_data.get("skills", [])
            if not skills:
                response_text = "I don't have enough skill data extracted from your resume to recommend specific jobs right now. Try uploading a more detailed CV!"
            else:
                jobs = database.search_jobs(skills)
                if not jobs:
                    response_text = "I couldn't find any direct matches in our local job database based on your skills right now."
                else:
                    resp = "Based on their skills, here are the best work opportunities available in various countries/regions:\n\n"
                    for j in jobs:
                        resp += f"• **{j[0]}** at {j[1]}\n  📍 **Location/Country:** {j[4]}\n  💰 **Expected Salary:** {j[3]}\n  ✅ *Requirements: {j[2]}*\n\n"
                    response_text = resp

        elif intent == "greeting":
            response_text = (
                f"Hello! I've completed the ResumeProbe analysis of **{name}'s** resume. "
                f"I can help you explore their **skills**, **experience**, **education**, **ATS score**, generate **interview questions**, or **recommend jobs**. "
                f"What would you like to dig into?"
            )

        elif intent == "name":
            if name == "Unknown":
                response_text = "I couldn't clearly extract the candidate's name from the resume."
            else:
                response_text = f"Based on the resume, the candidate's name is **{name}**."

        elif intent == "age":
            age = resume_data.get("age", "Unknown")
            dob = resume_data.get("dob", "Not found")
            if age == "Unknown":
                response_text = f"I couldn't find the Date of Birth in {name}'s resume to calculate their age."
            else:
                response_text = f"Based on the extracted Date of Birth ({dob}), {name}'s age is calculated to be **{age}** years old."

        elif intent == "summary":
            response_text = resume_data.get("summary", "No summary available from parsing.")

        elif intent == "skills":
            cats = resume_data.get("skills_by_category", {})
            if not cats:
                response_text = f"No specific technical skills were detected in {name}'s resume. The document may lack a dedicated skills section."
            else:
                lines = [f"**{cat}:** {', '.join(skills)}" for cat, skills in cats.items()]
                response_text = f"Here are the skills identified for **{name}** via ResumeProbe analysis:\n\n" + "\n".join(lines)

        elif intent == "experience":
            titles = resume_data.get("job_titles", [])
            dates = resume_data.get("dates_found", [])
            if not titles:
                response_text = f"No explicit job titles were extracted from {name}'s resume. The experience section may use non-standard formatting."
            else:
                resp = f"**{name}** has held the following roles: **{', '.join(titles)}**.\n\n"
                if dates:
                    resp += f"Date references found in the document: {', '.join(dates[:5])}."
                response_text = resp

        elif intent == "education":
            edu = resume_data.get("education", [])
            if not edu:
                response_text = f"No education records were detected for **{name}**. The resume may lack a formal education section or use unconventional formatting."
            else:
                response_text = f"**{name}'s** education details extracted by ResumeProbe:\n\n" + "\n".join(f"• {e}" for e in edu)

        elif intent == "ats_score":
            score = resume_data.get("ats_score", 0)
            jd_match = resume_data.get("jd_match_score")
            skills_count = len(resume_data.get("skills", []))
            grade = "Excellent" if score >= 80 else ("Good" if score >= 60 else ("Moderate" if score >= 45 else "Needs Improvement"))
            resp = (
                f"**ATS Compatibility Score: {score}/100 ({grade})**\n\n"
                f"This score was calculated based on:\n"
                f"• **{skills_count}** technical skills detected\n"
                f"• Contact info: {'✅ Present' if resume_data.get('email') != 'Not found' else '❌ Missing'}\n"
                f"• Education section: {'✅ Found' if resume_data.get('education') else '❌ Not found'}\n"
                f"• Job titles: {'✅ Found' if resume_data.get('job_titles') else '❌ Not found'}"
            )
            if jd_match is not None:
                resp += f"\n• **JD Match Score: {jd_match}%** — based on overlap with provided job description"
            response_text = resp

        elif intent == "strengths":
            strengths = resume_data.get("strengths", [])
            if not strengths:
                response_text = "No particular strengths were flagged in this analysis."
            else:
                response_text = f"**Key strengths identified for {name}:**\n\n" + "\n".join(f"✅ {s}" for s in strengths)

        elif intent == "red_flags":
            flags = resume_data.get("red_flags", [])
            if not flags or flags == ["No significant red flags identified"]:
                response_text = f"No significant red flags were found in {name}'s resume. It looks solid!"
            else:
                response_text = f"**Areas of concern for {name}:**\n\n" + "\n".join(f"⚠️ {f}" for f in flags)

        elif intent == "contact":
            email = resume_data.get("email", "Not found")
            phone = resume_data.get("phone", "Not found")
            response_text = (
                f"**Contact information for {name}:**\n\n"
                f"📧 Email: {email}\n"
                f"📞 Phone: {phone}"
            )

        elif intent == "interview_questions":
            questions = generate_interview_questions(resume_data, count=5)
            response_text = (
                f"Here are **5 tailored interview questions** for **{name}**, "
                f"generated based on their skill profile:\n\n" +
                "\n".join(f"**Q{i+1}.** {q}" for i, q in enumerate(questions))
            )

        elif intent == "hiring_decision":
            score = resume_data.get("ats_score", 0)
            flags = resume_data.get("red_flags", [])
            strengths = resume_data.get("strengths", [])
            real_flags = [f for f in flags if f != "No significant red flags identified"]
            if score >= 75 and len(real_flags) <= 1:
                decision = "**✅ Recommend for Interview**"
                rationale = f"Strong ATS score of {score}/100 with {len(strengths)} identified strengths and minimal concerns."
            elif score >= 55:
                decision = "**🟡 Consider with Caution**"
                rationale = f"Moderate ATS score of {score}/100. Some gaps exist but the candidate has relevant skills."
            else:
                decision = "**❌ Not Recommended at This Stage**"
                rationale = f"Low ATS score of {score}/100 and {len(real_flags)} red flag(s). Candidate may need upskilling."
            response_text = f"{decision}\n\n{rationale}\n\n**Red flags to address:** {', '.join(real_flags) if real_flags else 'None'}"

        elif intent == "jd_match":
            jd_match = resume_data.get("jd_match_score")
            missing = resume_data.get("jd_missing_skills", [])
            if jd_match is None:
                response_text = "No job description was provided during upload. Please re-upload with a JD to see the match analysis."
            else:
                grade = "Strong match" if jd_match >= 70 else ("Moderate match" if jd_match >= 45 else "Weak match")
                resp = f"**JD Match Score: {jd_match}% — {grade}**\n\n"
                if missing:
                    resp += f"**Skills required by JD but missing from resume:**\n" + "\n".join(f"• {s}" for s in missing[:6])
                else:
                    resp += "All key skills from the JD appear to be present in the resume!"
                response_text = resp

        else:
            response_text = (
                f"I'm your AI recruiter assistant for **{name}'s** resume. "
                f"I can answer questions about:\n\n"
                f"• **Skills** — What technologies do they know?\n"
                f"• **Experience** — What roles have they held?\n"
                f"• **Education** — What qualifications do they have?\n"
                f"• **ATS Score** — How well does the resume score?\n"
                f"• **Strengths & Red Flags** — Key positives and concerns\n"
                f"• **Interview Questions** — Generate targeted questions\n"
                f"• **Job Recommendations** — Find matching roles\n"
                f"• **Hiring Decision** — Should we shortlist them?\n"
                f"• **Memory** — Tell me 'remember that I prefer remote work'"
            )

    response_text += memory_context
    database.save_chat_log(session_id, "ai", response_text)
    return response_text

# ── API Endpoints ───────────────────────────────────────────────────────────────
@app.get("/")
def read_root():
    return FileResponse("../static/index.html")

@app.post("/api/upload")
async def upload_resume(file: UploadFile = File(...), job_description: str = Form(None)):
    os.makedirs("../uploads", exist_ok=True)
    file_path = f"../uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    try:
        text = extract_text(file_path, file.filename)
        if not text.strip():
            raise ValueError("Could not extract text from the uploaded file.")
        
        # Simple heuristic to fix PDF character spacing issue (e.g., "T e c h n i c a l")
        words = text.split()
        if words and sum(len(w) == 1 for w in words) / len(words) > 0.4:
            text = re.sub(r'(?<=\w) (?=\w)', '', text)

        parsed = parse_resume(text, file.filename, job_description)
        return {"status": "success", "file_name": file.filename, "analysis": parsed}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload/multiple")
async def upload_multiple(files: List[UploadFile] = File(...), job_description: str = Form(None)):
    os.makedirs("../uploads", exist_ok=True)
    all_analysis = []
    
    for file in files:
        file_path = f"../uploads/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        try:
            text = extract_text(file_path, file.filename)
            if not text.strip():
                continue
            
            # Fix spacing issues
            words = text.split()
            if words and sum(len(w) == 1 for w in words) / len(words) > 0.4:
                text = re.sub(r'(?<=\w) (?=\w)', '', text)

            parsed = parse_resume(text, file.filename, job_description)
            all_analysis.append({
                "file_name": file.filename,
                "analysis": parsed
            })
        except Exception as e:
            print(f"Error parsing {file.filename}: {e}")
            
    return {"status": "success", "results": all_analysis}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        from dotenv import load_dotenv
        import os
        load_dotenv()
        gemini_api_key = os.getenv("GEMINI_API_KEY")

        session_id = "default_session"
        facts = database.get_learned_facts(session_id)
        memory_context = f"\n\n[Learned Memory]: You previously learned these facts from the user: {facts}. Use them to answer accurately." if facts else ""

        if gemini_api_key and gemini_api_key != "your_gemini_api_key_here":
            try:
                from google import genai
                client = genai.Client(api_key=gemini_api_key)
                
                system_prompt = (
                    "You are an expert, strict, and highly experienced Senior HR Manager named ResumeProbe AI. "
                    "You conduct rigorous Master's level job interviews and evaluate candidates critically. "
                    "You understand and speak multiple languages fluently, including Tamil. Always answer in the language the user speaks to you. "
                    f"You have just analyzed a resume. Here is the parsed data: {request.resume_data}. "
                )
                if request.job_description:
                    system_prompt += f"Job Description: {request.job_description}. "
                
                system_prompt += (
                    "Answer the user's questions about the candidate based on the resume data in a highly professional, senior HR tone. "
                    "Ask challenging, high-level interview questions as a Senior HR would. "
                    "IMPORTANT: If the user corrects you, says they don't know and provides an answer, or explicitly teaches you a new fact (e.g., 'no, the correct answer is X', 'next time remember Y'), "
                    "you MUST extract that core fact and include it in your response wrapped in exactly <LEARN> tags, like this: <LEARN>fact to remember</LEARN>. "
                    "Otherwise, answer normally."
                )
                system_prompt += memory_context

                # Format history for Gemini
                contents = [{"role": "user", "parts": [{"text": system_prompt}]}, {"role": "model", "parts": [{"text": "Understood. I will act as ResumeProbe AI."}]}]
                
                for msg in request.history[-5:]: # Keep last 5 messages for context
                    role = "user" if msg.role == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": msg.content}]})
                
                contents.append({"role": "user", "parts": [{"text": request.message}]})

                response = client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=contents
                )
                
                response_text = response.text
                
                # Check for <LEARN> tags
                learn_match = re.search(r'<LEARN>(.*?)</LEARN>', response_text, re.IGNORECASE | re.DOTALL)
                if learn_match:
                    new_fact = learn_match.group(1).strip()
                    database.save_learned_fact(session_id, new_fact)
                    # Remove the tag from the final response
                    response_text = re.sub(r'<LEARN>.*?</LEARN>', '', response_text, flags=re.IGNORECASE | re.DOTALL).strip()
                    
                return {"response": response_text, "intent": "gemini"}
            except Exception as api_error:
                print(f"Gemini API error: {api_error}. Falling back to local NLP.")
                # Fall through to local NLP

        # Fallback to Local Rule-Based NLP if no valid API key or API fails
        intent = detect_intent(request.message)
        response = build_chat_response(intent, request.message, request.resume_data, request.job_description, request.history)
        return {"response": response, "intent": intent}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/audio")
async def chat_audio(audio: UploadFile = File(...), candidate_data: str = Form(...), history: str = Form(...)):
    try:
        from dotenv import load_dotenv
        import os
        from openai import OpenAI
        from gtts import gTTS
        load_dotenv()
        
        # Save uploaded audio file
        os.makedirs("../uploads/audio", exist_ok=True)
        audio_path = f"../uploads/audio/{uuid.uuid4()}_{audio.filename}"
        with open(audio_path, "wb") as buffer:
            shutil.copyfileobj(audio.file, buffer)

        openai_api_key = os.getenv("OPENAI_API_KEY")
        transcribed_text = "Hello, this is a mock transcription because no API key was found."

        if openai_api_key and openai_api_key != "your_openai_api_key_here":
            client = OpenAI(api_key=openai_api_key)
            with open(audio_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1", 
                    file=audio_file
                )
            transcribed_text = transcript.text

        # 2. Get LLM Response
        cand_dict = json.loads(candidate_data)
        hist_list = json.loads(history)
        
        # Call the existing chat logic (fallback to text-based if no API)
        chat_req = ChatRequest(message=transcribed_text, history=[ChatMessage(**m) for m in hist_list], resume_data=cand_dict)
        
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        ai_response_text = ""
        
        if gemini_api_key and gemini_api_key != "your_gemini_api_key_here":
            from google import genai
            client = genai.Client(api_key=gemini_api_key)
            system_prompt = (
                "You are an expert, strict, and highly experienced Senior HR Manager named ResumeProbe AI. "
                "You understand and speak multiple languages fluently, including Tamil. "
                f"You have just analyzed a resume. Here is the parsed data: {chat_req.resume_data}. "
                "Answer the user's questions about the candidate based on the resume data in a highly professional, senior HR tone. "
                "Ask challenging interview questions as a Senior HR would. Keep responses conversational and concise since they will be read aloud. "
                "IMPORTANT: If the user corrects you or teaches you a new fact, include it in your response wrapped in exactly <LEARN> tags: <LEARN>fact</LEARN>."
            )
            session_id = "default_session"
            facts = database.get_learned_facts(session_id)
            if facts:
                system_prompt += f" [Learned Memory]: You previously learned: {facts}."
            contents = [{"role": "user", "parts": [{"text": system_prompt}]}, {"role": "model", "parts": [{"text": "Understood."}]}]
            for msg in chat_req.history[-5:]:
                role = "user" if msg.role == "user" else "model"
                contents.append({"role": role, "parts": [{"text": msg.content}]})
            contents.append({"role": "user", "parts": [{"text": chat_req.message}]})
            
            response = client.models.generate_content(model='gemini-2.5-flash', contents=contents)
            ai_response_text = response.text
            
            # Check for <LEARN> tags
            learn_match = re.search(r'<LEARN>(.*?)</LEARN>', ai_response_text, re.IGNORECASE | re.DOTALL)
            if learn_match:
                new_fact = learn_match.group(1).strip()
                database.save_learned_fact("default_session", new_fact)
                ai_response_text = re.sub(r'<LEARN>.*?</LEARN>', '', ai_response_text, flags=re.IGNORECASE | re.DOTALL).strip()
        else:
            intent = detect_intent(chat_req.message)
            ai_response_text = build_chat_response(intent, chat_req.message, chat_req.resume_data, None, chat_req.history)

        # 3. Generate TTS Audio
        tts = gTTS(text=ai_response_text, lang='en', slow=False)
        tts_filename = f"{uuid.uuid4()}_response.mp3"
        os.makedirs("../static/audio", exist_ok=True)
        tts_filepath = f"../static/audio/{tts_filename}"
        tts.save(tts_filepath)
        
        audio_url = f"/static/audio/{tts_filename}"

        return {
            "transcription": transcribed_text,
            "response": ai_response_text,
            "audio_url": audio_url
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
