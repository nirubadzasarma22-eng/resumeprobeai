import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()
    
    # Layouts
    title_slide_layout = prs.slide_layouts[0] # Cover Page
    bullet_slide_layout = prs.slide_layouts[1] # Standard content
    picture_slide_layout = prs.slide_layouts[5] # Blank / Title only for custom placement

    # Paths to our generated images
    img_ai = r"C:\Users\DELL\.gemini\antigravity\brain\80cf8cb8-4e3b-4cbc-9368-bd0c03cf5cf1\ai_concept_1778343939602.png"
    img_bot = r"C:\Users\DELL\.gemini\antigravity\brain\80cf8cb8-4e3b-4cbc-9368-bd0c03cf5cf1\chatbot_recruitment_1778343986101.png"

    slides_data = [
        # 1. Cover Page
        {
            "title": "Artificial Intelligence & ResumeProbe AI",
            "content": ["Intelligent Recruitment Assistant", "Coursework 2 Project Presentation"],
            "layout": title_slide_layout
        },
        # 2. Introduction to AI
        {
            "title": "1. Introduction to Artificial Intelligence",
            "content": [
                "• What is AI? It is the simulation of human intelligence by machines.",
                "• Goal: To build systems that can learn, reason, and act independently.",
                "• Example: AI can read a document, understand its context, and answer questions about it, much like a human would."
            ],
            "layout": bullet_slide_layout,
            "image": img_ai,
            "img_pos": {"left": Inches(6.5), "top": Inches(2.0), "width": Inches(3.0)} # Small picture on the right
        },
        # 3. Pioneers of AI
        {
            "title": "2. Who Invented AI?",
            "content": [
                "• Alan Turing (1950): Created the 'Turing Test'. He asked, 'Can machines think?'",
                "• John McCarthy (1956): He is the father of AI. He officially coined the term 'Artificial Intelligence'.",
                "• Example: Today's modern Chatbots are the direct result of Turing's early vision of machine conversation."
            ],
            "layout": bullet_slide_layout
        },
        # 4. Key AI Concepts & Examples
        {
            "title": "3. Types of AI with Examples",
            "content": [
                "• Narrow AI: Good at one specific task. (Example: Apple Siri, Google Maps, or Resume Screening).",
                "• General AI (AGI): Human-level intelligence across all tasks. (Example: AI from Sci-Fi movies like Jarvis).",
                "• Our Project: ResumeProbe uses 'Narrow AI' specifically trained for HR & Recruitment."
            ],
            "layout": bullet_slide_layout
        },
        # 5. Problem Statement
        {
            "title": "4. The Problem: Manual Recruitment",
            "content": [
                "• Reading hundreds of resumes is very slow and boring.",
                "• Human bias might reject a highly talented candidate.",
                "• Example: A recruiter might miss a candidate's 'Python' skill because they were tired."
            ],
            "layout": bullet_slide_layout
        },
        # 6. Our Solution
        {
            "title": "5. Our Solution: ResumeProbe AI",
            "content": [
                "• An AI assistant that acts as an automated 'Senior Recruiter'.",
                "• Parses resumes instantly and extracts skills automatically.",
                "• Example: You upload a CV, and within 2 seconds, the AI tells you the candidate's exact ATS score."
            ],
            "layout": bullet_slide_layout,
            "image": img_bot,
            "img_pos": {"left": Inches(6.5), "top": Inches(2.5), "width": Inches(3.0)} # Small picture on the right
        },
        # 7. System Architecture
        {
            "title": "6. How It Works (Architecture)",
            "content": [
                "• Frontend: Clean, glassmorphism UI built with HTML/CSS.",
                "• Backend: Fast and secure Python FastAPI server.",
                "• Hybrid AI Engine: Uses both Local NLP (for privacy) and Google Gemini AI (for advanced chat)."
            ],
            "layout": bullet_slide_layout
        },
        # 8. Chatbot Examples
        {
            "title": "7. Multilingual Chatbot (Examples)",
            "content": [
                "• Users can chat with the AI to ask questions about the resume.",
                "• English Example: 'What is the candidate's ATS score?'",
                "• Tamil Example: 'Intha candidate-ku enna skills theriyum?' (What skills does this candidate know?)",
                "• The AI dynamically generates answers based on the extracted data."
            ],
            "layout": bullet_slide_layout
        },
        # 9. Interview Question Generator
        {
            "title": "8. AI Interview Question Generation",
            "content": [
                "• The AI creates specific questions based on the candidate's skills.",
                "• Example 1: If 'React' is found -> 'Explain the Virtual DOM in React.'",
                "• Example 2: If 'Python' is found -> 'What is the difference between a list and a tuple?'",
                "• Benefit: Saves massive preparation time for HR."
            ],
            "layout": bullet_slide_layout
        },
        # 10. Conclusion
        {
            "title": "9. Conclusion",
            "content": [
                "• ResumeProbe AI transforms hours of manual work into seconds.",
                "• It guarantees fairness and efficiency in hiring.",
                "• It demonstrates the immense power of Applied Artificial Intelligence in solving real-world problems."
            ],
            "layout": bullet_slide_layout
        },
        # 11. Thank You Slide
        {
            "title": "Thank You",
            "content": [
                "Any Questions?"
            ],
            "layout": title_slide_layout # Center aligned clean text
        }
    ]

    for slide_info in slides_data:
        slide = prs.slides.add_slide(slide_info["layout"])
        title = slide.shapes.title
        title.text = slide_info["title"]
        
        # Add text content
        if "content" in slide_info and len(slide.placeholders) > 1 and slide_info["content"]:
            content = slide.placeholders[1]
            tf = content.text_frame
            tf.text = slide_info["content"][0]
            for point in slide_info["content"][1:]:
                p = tf.add_paragraph()
                p.text = point
                
        # Add small image if specified
        if "image" in slide_info and os.path.exists(slide_info["image"]):
            pos = slide_info["img_pos"]
            slide.shapes.add_picture(slide_info["image"], pos["left"], pos["top"], width=pos["width"])

    prs.save('ResumeProbe_AI_Presentation_Final.pptx')
    print("Presentation created successfully as ResumeProbe_AI_Presentation_Final.pptx")

if __name__ == "__main__":
    create_presentation()
