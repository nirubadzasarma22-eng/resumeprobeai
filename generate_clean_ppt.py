import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

prs = Presentation()
# Set 16:9 Aspect Ratio for a wide, clean layout
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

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

def create_title_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6]) # Blank slide
    
    # Title
    txBox = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11.33), Inches(1.5))
    tf = txBox.text_frame
    p = tf.add_paragraph()
    p.text = "ResumeProbe AI: Intelligent Recruitment Chatbot"
    p.font.size = Pt(44)
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    p.font.color.rgb = RGBColor(0, 51, 102)
    
    # Subtitle
    txBox2 = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(11.33), Inches(1))
    tf2 = txBox2.text_frame
    p2 = tf2.add_paragraph()
    p2.text = "🎓 Final Year Project Presentation\nLondon Metropolitan University"
    p2.font.size = Pt(24)
    p2.alignment = PP_ALIGN.CENTER

create_title_slide()

def add_slide_clean(title_text, subtitle_text, bullet_points, img_path=None):
    slide = prs.slides.add_slide(prs.slide_layouts[5]) # Title only
    title = slide.shapes.title
    title.text = title_text
    title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
    title.text_frame.paragraphs[0].font.bold = True
    
    # Text box for content
    txBox_width = Inches(6) if img_path and os.path.exists(img_path) else Inches(11.33)
    txBox = slide.shapes.add_textbox(Inches(1), Inches(1.8), txBox_width, Inches(5))
    tf = txBox.text_frame
    tf.word_wrap = True
    
    # Subtitle
    p = tf.add_paragraph()
    p.text = subtitle_text
    p.font.bold = True
    p.font.size = Pt(28)
    p.font.color.rgb = RGBColor(0, 102, 204)
    p.space_after = Pt(14)
    
    # Bullets
    for point in bullet_points:
        p = tf.add_paragraph()
        p.text = "• " + point
        p.font.size = Pt(20)
        p.space_after = Pt(12)
        
    # Image
    if img_path and os.path.exists(img_path):
        try:
            # We place the image on the right. x = 7.5, y = 1.8, height = 5.0
            slide.shapes.add_picture(img_path, Inches(7.5), Inches(1.8), height=Inches(5))
        except Exception as e:
            print(f"Error adding image {img_path}: {e}")

add_slide_clean("Introduction", "🤖 What is ResumeProbe AI?", [
    "ResumeProbe AI is an advanced, AI-powered chatbot designed specifically for HR and recruitment.",
    "It automates the resume screening process.",
    "Provides a conversational interface to interact with candidate data easily."
], intro_img)

add_slide_clean("The Problem", "⚠️ Challenges in Traditional Recruitment", [
    "Time-Consuming: Manually screening hundreds of resumes takes days.",
    "Human Bias: Risk of unconscious bias during manual selection.",
    "Inefficiency: High chance of missing out on top talent due to fatigue.",
    "Poor Candidate Experience: Slow response times to applicants."
], problem_img)

add_slide_clean("Our Solution", "💡 AI-Powered Automation", [
    "Automating resume parsing and data extraction.",
    "Instant matching of candidates to job descriptions.",
    "24/7 availability for querying candidate details via a chatbot interface.",
    "Standardized and unbiased initial screening."
], solution_img)

add_slide_clean("Project Objectives", "🎯 Key Goals of the Project", [
    "To build a high-accuracy Natural Language Processing (NLP) model for parsing resumes.",
    "To create an intuitive conversational UI for recruiters.",
    "To integrate Google Gemini AI for deep resume analysis.",
    "To generate automated, professional interview questions based on candidate skills."
])

add_slide_clean("Project Scope", "🔭 Boundaries and Capabilities", [
    "In-Scope: PDF/DOCX resume parsing, skill matching, intent recognition, dynamic Q&A generation.",
    "Out-of-Scope: Video interviewing, final hiring decisions, payroll management."
])

add_slide_clean("Core Features", "✨ Smart Parsing & Matching", [
    "Intelligent Parsing: Extracts Name, Email, Phone, Skills, and Experience from any layout.",
    "Automated Scoring: Ranks resumes based on the provided job description.",
    "Multi-format Support: Handles various document formats seamlessly."
])

add_slide_clean("Conversational AI Interface", "💬 NLP & Intent Recognition", [
    "Ask questions in natural language (e.g., 'Find me candidates with Python skills').",
    "Context-aware responses powered by advanced Large Language Models (LLMs).",
    "Professional, bias-free, and sleek communication tone."
], chat_img)

add_slide_clean("Target Audience", "👥 Who will use ResumeProbe AI?", [
    "Human Resource (HR) Managers",
    "Technical Recruiters",
    "Startup Founders looking to scale their team",
    "Recruitment Agencies"
])

add_slide_clean("Technology Stack", "💻 Tools and Frameworks", [
    "Backend: Python, FastAPI / Flask",
    "Frontend: Next.js / React (Modern UI/UX)",
    "AI/NLP: Google Gemini AI, NLTK/Spacy",
    "Styling: Tailwind CSS (For a premium aesthetic look)"
])

add_slide_clean("System Architecture", "🏗️ Under the Hood", [
    "The frontend captures the user query/resume.",
    "Backend processes the file and sends text to the AI module.",
    "Gemini AI processes the context and returns structured JSON or natural language response.",
    "Data is displayed beautifully on the UI."
], arch_img)

add_slide_clean("Use Case Diagram", "📊 System Interactions", [
    "Shows how the Primary Actor (Recruiter) interacts with the system.",
    "Highlights use cases like: Upload Resume, Query Candidates, View Analytics, Generate Questions."
], usecase_img)

add_slide_clean("Application Workflow", "🔄 Step-by-Step Process", [
    "Recruiter logs into the dashboard.",
    "Uploads a batch of resumes.",
    "System parses and indexes the data.",
    "Recruiter uses the Chatbot to filter candidates.",
    "System generates specific interview questions for shortlisted candidates."
], flow_img)

add_slide_clean("User Interface Showcase", "🖼️ Clean and Professional Design", [
    "Designed with modern web aesthetics (Glassmorphism, smooth animations).",
    "Highly responsive layout for mobile and desktop.",
    "Intuitive user experience minimizing the learning curve for HR teams."
], home_img)

add_slide_clean("Security & Privacy", "🔒 Protecting Candidate Data", [
    "Secure file upload handling.",
    "Data anonymization where necessary to prevent bias.",
    "No candidate data is permanently used to train public AI models."
])

add_slide_clean("Challenges Faced", "🧩 Overcoming Obstacles", [
    "Data Extraction: Handling highly unstructured and creative resume formats.",
    "Hallucinations: Tuning the AI prompt to prevent it from making up fake skills.",
    "Performance: Reducing API response time to make the chatbot feel instantaneous."
])

add_slide_clean("Future Enhancements", "🚀 What's Next?", [
    "Integration with LinkedIn and standard Job Boards (Indeed, Glassdoor).",
    "Adding an automated Email trigger system for scheduling interviews.",
    "Audio/Voice-based interviewing bot for initial candidate screening."
])

add_slide_clean("Conclusion", "📌 Final Thoughts", [
    "ResumeProbe AI successfully bridges the gap between traditional recruitment and modern AI efficiency.",
    "It significantly reduces manual workload and biased hiring.",
    "Ready to transform the HR landscape."
])

def create_thankyou_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6]) # Blank slide
    if os.path.exists(thankyou_img):
        try:
            slide.shapes.add_picture(thankyou_img, 0, 0, width=Inches(13.333), height=Inches(7.5))
        except Exception:
            pass
            
    txBox = slide.shapes.add_textbox(Inches(0), Inches(2.5), Inches(13.333), Inches(2))
    tf = txBox.text_frame
    p = tf.add_paragraph()
    p.text = "Thank You!"
    p.font.size = Pt(80)
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    p.font.color.rgb = RGBColor(255, 255, 255)
    
    p2 = tf.add_paragraph()
    p2.text = "Any Questions?"
    p2.font.size = Pt(45)
    p2.alignment = PP_ALIGN.CENTER
    p2.font.color.rgb = RGBColor(255, 255, 255)

create_thankyou_slide()

prs.save("ResumeProbe_AI_Presentation_FINAL.pptx")
print("Clean Presentation saved successfully!")
