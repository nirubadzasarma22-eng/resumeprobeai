import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

prs = Presentation()

# Image Paths
intro_img = r"C:\Users\DELL\.gemini\antigravity\brain\dbe0a2d5-d09d-4fb0-af8e-cf719c4d4f24\ppt_intro_1778473151849.png"
problem_img = r"C:\Users\DELL\.gemini\antigravity\brain\dbe0a2d5-d09d-4fb0-af8e-cf719c4d4f24\ppt_problem_1778473294526.png"
solution_img = r"C:\Users\DELL\.gemini\antigravity\brain\dbe0a2d5-d09d-4fb0-af8e-cf719c4d4f24\ppt_solution_1778473407290.png"
thankyou_img = r"C:\Users\DELL\.gemini\antigravity\brain\dbe0a2d5-d09d-4fb0-af8e-cf719c4d4f24\ppt_thankyou_1778473426522.png"
arch_img = r"c:\Users\DELL\Desktop\Chatbot\arch.png"
usecase_img = r"c:\Users\DELL\Desktop\Chatbot\usecase.png"
flow_img = r"c:\Users\DELL\Desktop\Chatbot\flow.png"
home_img = r"c:\Users\DELL\Desktop\Chatbot\test_home.png"
chat_img = r"c:\Users\DELL\Desktop\Chatbot\test_chat.png"

# Slide 1: Title
slide = prs.slides.add_slide(prs.slide_layouts[0])
title = slide.shapes.title
subtitle = slide.placeholders[1]
title.text = "ResumeProbe AI: Intelligent Recruitment Chatbot"
subtitle.text = "🎓 Final Year Project Presentation\nLondon Metropolitan University"

# Helper to add a slide with text and optionally an image
def add_slide_with_image(title_text, subtitle_text, bullet_points, img_path=None):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = title_text
    
    body_shape = slide.shapes.placeholders[1]
    
    if img_path and os.path.exists(img_path):
        # Adjust text box to take left 50%
        body_shape.width = Inches(4.5)
        # Insert image on the right
        try:
            slide.shapes.add_picture(img_path, Inches(5.0), Inches(2.0), width=Inches(4.5))
        except Exception as e:
            print("Could not add image:", e)
            body_shape.width = Inches(9)
    else:
        body_shape.width = Inches(9) # Full width

    tf = body_shape.text_frame
    tf.text = subtitle_text
    
    for point in bullet_points:
        p = tf.add_paragraph()
        p.text = point
        p.level = 1

# Add slides
add_slide_with_image("Introduction", "🤖 What is ResumeProbe AI?", [
    "ResumeProbe AI is an advanced, AI-powered chatbot designed specifically for HR and recruitment.",
    "It automates the resume screening process, saving valuable time.",
    "Provides a conversational interface to interact with candidate data easily.",
    "Bridges the gap between technical data extraction and natural language querying.",
    "Aims to transform how recruitment agencies and HR departments filter talent."
], intro_img)

add_slide_with_image("The Problem", "⚠️ Challenges in Traditional Recruitment", [
    "Time-Consuming: Manually screening hundreds of resumes takes days or weeks.",
    "Human Bias: Risk of unconscious bias during manual selection and shortlisting.",
    "Inefficiency: High chance of missing out on top talent due to reviewer fatigue.",
    "Poor Candidate Experience: Slow response times to applicants due to bottlenecks.",
    "Data Silos: Difficult to maintain and query historical applicant data effectively."
], problem_img)

add_slide_with_image("Our Solution", "💡 AI-Powered Automation", [
    "Automating resume parsing and data extraction with high precision.",
    "Instant matching and ranking of candidates to specific job descriptions.",
    "24/7 availability for querying candidate details via a chatbot interface.",
    "Standardized and unbiased initial screening process.",
    "Centralized dashboard for viewing parsed candidate profiles and analytics."
], solution_img)

add_slide_with_image("Why Do Users Need a Chatbot?", "🤖 Rethinking HR Interactions", [
    "Overcomes Static Dashboards: Traditional systems require complex filters and clicks to find data.",
    "Natural Interaction: Recruiters can simply type questions like 'What are their main strengths?' instead of navigating menus.",
    "Instant Information Retrieval: Provides direct, immediate answers about ATS scores, skills, and experience.",
    "Reduces Cognitive Load: Summarizes lengthy 2-3 page resumes into bite-sized, easily readable chat responses.",
    "Boosts Efficiency: Allows HR teams to screen and filter candidates on-the-fly, significantly saving time."
])

add_slide_with_image("Literature Review", "📚 Existing Solutions vs. Our Approach", [
    "Traditional ATS (Applicant Tracking Systems): Often rely on exact keyword matching, missing contextual skills.",
    "Standard LLMs: Expensive, require internet, and are prone to hallucinations and privacy risks.",
    "Our Approach: Robust local Python-based NLP system that processes resumes entirely offline without third-party APIs.",
    "Advantage: Higher accuracy in data extraction, strict data privacy, and zero API costs."
])

add_slide_with_image("Project Objectives", "🎯 Key Goals of the Project", [
    "To build a high-accuracy Natural Language Processing (NLP) model for parsing resumes.",
    "To create an intuitive conversational UI for recruiters to easily query data.",
    "To perform deep resume analysis using local Python text extraction and rule-based NLP techniques.",
    "To generate automated, professional interview questions based on candidate skills.",
    "To evaluate the system's efficiency against manual screening processes."
])

add_slide_with_image("Project Scope", "🔭 Boundaries and Capabilities", [
    "In-Scope: PDF/DOCX resume parsing, skill matching, intent recognition, dynamic Q&A generation.",
    "In-Scope: User-friendly web interface and conversational chatbot.",
    "Out-of-Scope: Video interviewing, final hiring decisions, payroll management.",
    "Out-of-Scope: Integration with third-party enterprise ATS systems for this phase."
])

add_slide_with_image("Core Features", "✨ Smart Parsing & Matching", [
    "Local Document Parsing: Extracts text securely from PDFs using pypdf locally without external APIs.",
    "Rule-Based Skill Extraction: Identifies technical skills by matching against a robust local database.",
    "Dynamic ATS Scoring: Calculates simulated ATS scores based on keyword frequency and matched skills.",
    "Structured Analysis: Automatically generates candidate summaries, strengths, and experience timelines."
])

add_slide_with_image("Chatbot Implementation & Logic", "💬 Intent Recognition Model", [
    "Rule-Based Chat System: Uses local intent recognition to answer recruiter queries accurately.",
    "Keyword Triggers: Specialized responses when queried about 'experience', 'skills', 'score', or 'strengths'.",
    "Context-Aware Responses: Pulls from the locally parsed resume data to answer specific questions.",
    "FastAPI Integration: Ensures ultra-fast, asynchronous communication between the chat UI and backend."
], chat_img)

add_slide_with_image("Target Audience", "👥 Who will use ResumeProbe AI?", [
    "Human Resource (HR) Managers seeking to streamline their workflow.",
    "Technical Recruiters who need precise skill-matching capabilities.",
    "Startup Founders looking to scale their team efficiently.",
    "Recruitment Agencies managing large pools of applicants daily."
])

add_slide_with_image("Technology Stack", "💻 Tools and Frameworks", [
    "Backend Framework: Python with FastAPI (for high-performance API endpoints)",
    "Frontend UI: HTML, CSS, JavaScript (Vanilla implementation for flexibility)",
    "Document Processing: pypdf (for local, secure PDF text extraction)",
    "NLP/Matching Logic: Rule-based string matching and regex logic",
    "Server: Uvicorn ASGI server for local hosting and testing"
])

add_slide_with_image("System Architecture", "🏗️ Under the Hood", [
    "The frontend captures the user query/resume.",
    "Backend processes the file and securely extracts text using local Python modules.",
    "Local rule-based NLP engine evaluates candidate skills and returns structured JSON responses.",
    "Data is displayed beautifully on the UI."
], arch_img)

add_slide_with_image("Use Case Diagram", "📊 System Interactions", [
    "Shows how the Primary Actor (Recruiter) interacts with the system.",
    "Highlights use cases like: Upload Resume, Query Candidates, View Analytics, Generate Questions."
], usecase_img)

add_slide_with_image("Application Workflow", "🔄 Step-by-Step Process", [
    "1. Recruiter logs into the intuitive dashboard interface.",
    "2. Uploads a batch of resumes (PDF/DOCX).",
    "3. System parses, extracts, and securely indexes the applicant data.",
    "4. Recruiter uses the Chatbot to filter candidates using natural language.",
    "5. System retrieves best matches and displays summaries instantly.",
    "6. System generates specific interview questions for shortlisted candidates."
], flow_img)

add_slide_with_image("User Interface Showcase", "🖼️ Clean and Professional Design", [
    "Designed with modern web aesthetics (Glassmorphism, smooth animations).",
    "Highly responsive layout for mobile and desktop.",
    "Intuitive user experience minimizing the learning curve for HR teams."
], home_img)

add_slide_with_image("Security & Privacy", "🔒 Protecting Candidate Data", [
    "Secure file upload handling and local processing where possible.",
    "Data anonymization techniques to prevent unconscious hiring bias.",
    "Strict adherence to data protection principles (GDPR compliance in mind).",
    "No candidate data is permanently used to train public AI models.",
    "Files can be securely purged after the hiring cycle ends."
])

add_slide_with_image("Challenges Faced", "🧩 Overcoming Obstacles", [
    "Data Extraction: Handling highly unstructured and creative resume formats.",
    "Accuracy: Refining the local skill-matching algorithm to accurately identify complex variations of keywords.",
    "Performance Optimization: Reducing local parsing time to make the chatbot feel instantaneous.",
    "UI/UX Design: Creating an interface that balances advanced capabilities with simplicity."
])

add_slide_with_image("Future Enhancements", "🚀 What's Next?", [
    "Integration with LinkedIn and standard Job Boards (Indeed, Glassdoor) via APIs.",
    "Adding an automated Email trigger system for scheduling interviews and updates.",
    "Audio/Voice-based interviewing bot for initial pre-screening of candidates.",
    "Advanced Analytics Dashboard for HR metrics (Time-to-hire, diversity stats)."
])

# Conclusion Slide
add_slide_with_image("Conclusion", "📌 Final Thoughts", [
    "ResumeProbe AI successfully bridges the gap between traditional recruitment and modern AI efficiency.",
    "It significantly reduces manual workload, reviewer fatigue, and biased hiring.",
    "Provides a scalable solution that adapts to various recruitment needs.",
    "Ready to transform the HR landscape and elevate the candidate experience."
])

# Thank You Page
slide = prs.slides.add_slide(prs.slide_layouts[6]) # Blank slide
try:
    slide.shapes.add_picture(thankyou_img, 0, 0, width=Inches(10), height=Inches(7.5))
except Exception as e:
    print(e)
txBox = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(6), Inches(1))
tf = txBox.text_frame
p = tf.add_paragraph()
p.text = "Thank You!"
p.font.size = Pt(60)
p.font.bold = True
p.alignment = PP_ALIGN.CENTER
p.font.color.rgb = RGBColor(255, 255, 255)

p2 = tf.add_paragraph()
p2.text = "Any Questions?"
p2.font.size = Pt(40)
p2.alignment = PP_ALIGN.CENTER
p2.font.color.rgb = RGBColor(255, 255, 255)

prs.save("ResumeProbe_AI_Presentation_V2.pptx")
print("Presentation with images saved successfully!")
