import os
import shutil
import re
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pypdf import PdfReader
from nlp_engine import LocalNLPModel
import threading
import time
import webbrowser

app = FastAPI(title="ResumeProbe AI")

# Initialize custom NLP Model
nlp_model = LocalNLPModel("intents.json")
learning_state = {"is_learning": False, "pending_question": ""}

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage]
    resume_data: dict
    job_description: Optional[str] = None

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/api/upload")
async def upload_resume(file: UploadFile = File(...), job_description: str = Form(None)):
    # Save uploaded file temporarily
    file_path = f"uploads/{file.filename}"
    os.makedirs("uploads", exist_ok=True)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # Academic Local NLP Approach: Extract Text locally without APIs
        text = ""
        if file.filename.lower().endswith('.pdf'):
            reader = PdfReader(file_path)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
                
        # Extract DOB and calculate age
        import re
        from datetime import datetime
        dob_match = re.search(r'(?i)(?:date of birth|dob|birth date)[\s:/-]*(\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4}[./-]\d{1,2}[./-]\d{1,2})', text)
        age = "Unknown"
        if dob_match:
            try:
                year = re.search(r'(\d{4})', dob_match.group(1))
                if year:
                    age = str(datetime.now().year - int(year.group(1)))
            except:
                pass
                
        # Mocking NLP extraction using rule-based/regex approaches for academic demo
        skills_db = ["python", "javascript", "react", "fastapi", "machine learning", "nlp", "html", "css", "sql", "java", "c++"]
        found_skills = [skill for skill in skills_db if skill.lower() in text.lower()]
        
        # Name extraction heuristic
        name = file.filename.split('.')[0].replace('_', ' ').replace('-', ' ').title()
        
        parsed_data = {
            "candidate_name": name,
            "age": age,
            "summary": "Extracted from document locally using rule-based parsing. Candidate shows experience in matching fields.",
            "strengths": ["Local document parsed successfully", f"Found {len(found_skills)} technical skills"],
            "red_flags": ["Missing contact info" if "email" not in text.lower() else "None detected locally"],
            "skills": found_skills if found_skills else ["General IT Skills"],
            "experience_timeline": [{"role": "Simulated Role", "company": "Academic Demo Corp", "duration": "2020-Present"}],
            "ats_score": min(100, 60 + len(found_skills) * 5)  # Mock score based on skills found
        }
            
        return {
            "status": "success",
            "file_uri": file_path,
            "file_name": file.filename,
            "analysis": parsed_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        user_message = request.message.strip()
        global learning_state
        
        # 1. Handle Self-Learning Mode
        if learning_state["is_learning"]:
            nlp_model.learn_new_intent(learning_state["pending_question"], user_message)
            learning_state["is_learning"] = False
            learning_state["pending_question"] = ""
            return {"response": "Thank you! I have successfully updated my dataset and retrained my model with this new knowledge. Test it out!"}

        # 2. Predict Intent using Custom NLP Model
        intent_tag, confidence = nlp_model.predict(user_message)
        
        # Confidence Threshold for triggering Self-Learning
        if confidence < 0.2 or not intent_tag:
            learning_state["is_learning"] = True
            learning_state["pending_question"] = user_message.lower()
            return {"response": "I am an evolving AI model and I don't recognize this query in my dataset. What should be the correct response for this?"}
            
        # 3. Fetch Response and Inject Dynamic Resume Data
        response_text = nlp_model.get_response(intent_tag)
        
        # Make the response sound like a Senior HR
        if intent_tag != "greeting":
            response_text = "As a Senior HR Manager evaluating this profile: " + response_text
            
        if "{skills}" in response_text:
            skills = request.resume_data.get("skills", ["General Skills"])
            response_text = response_text.replace("{skills}", ", ".join(skills))
        if "{score}" in response_text:
            score = request.resume_data.get("ats_score", 0)
            response_text = response_text.replace("{score}", str(score))
        if "{strengths}" in response_text:
            strengths = request.resume_data.get("strengths", ["Good candidate"])
            response_text = response_text.replace("{strengths}", ", ".join(strengths))
        if "{age}" in response_text:
            age = request.resume_data.get("age", "Unknown")
            if age == "Unknown":
                response_text = "I couldn't find the Date of Birth in the resume to calculate the age."
            else:
                response_text = response_text.replace("{age}", str(age))
            
        return {"response": response_text}
        
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
