from docx import Document

doc = Document("Final_Project_Proposal_Approval_Form (3).docx")

# Table 0
# Project Topic:
topic_cell = doc.tables[0].rows[5].cells[1]
topic_cell.text = "IntelliBus: An AI-Optimized Bus Ticketing and Fleet Management System with Predictive Demand Analytics"

# Brief Description:
desc_cell = doc.tables[0].rows[7].cells[0]
desc_cell.text = "IntelliBus is a comprehensive, cloud-based public transport management system designed to digitize and streamline bus ticket booking and fleet operations. The system comprises a user-friendly web interface for passengers to search routes, view real-time seat availability, and book tickets seamlessly. For administrators and bus operators, it provides a centralized dashboard to manage bus schedules, monitor fleet status, and track revenue. The project aims to eliminate the inefficiencies of manual ticketing and provide a modernized, accessible transit experience for commuters."

# Table 1
# Uniqueness of the project (T1 R1 C0)
uniq_cell = doc.tables[1].rows[1].cells[0]
uniq_cell.text = "• AI-Powered Demand Prediction: Analyzes historical data to forecast passenger traffic on specific routes."
uniq_cell.add_paragraph("• Dynamic Fleet Allocation: Automatically suggests adding buses to high-demand routes to prevent overcrowding.")
uniq_cell.add_paragraph("• Smart Passenger Recommendations: Suggests optimal travel times and alternative routes during peak hours.")
uniq_cell.add_paragraph("• Automated Dashboard Analytics: Provides real-time insights for operators on revenue and operational efficiency.")

# Your Contribution (T1 R3 C0)
contrib_cell = doc.tables[1].rows[3].cells[0]
contrib_cell.text = "• Full-Stack Implementation: Developing the complete end-to-end web application including the UI and RESTful backend."
contrib_cell.add_paragraph("• Machine Learning Integration: Researching and training time-series forecasting models using Python.")
contrib_cell.add_paragraph("• Core Algorithm Development: Creating the logic that connects AI predictions with real-time bus scheduling and ticket booking.")
contrib_cell.add_paragraph("• Database Architecture: Designing a scalable database to handle real-time bookings and large-scale historical transit data.")

# Table 3
# Student Consent (T3 R1 C1)
consent_cell = doc.tables[3].rows[1].cells[1]
consent_cell.text = "I am highly interested in pursuing the development of the IntelliBus system alongside its research aspects. I believe that exploring predictive analytics in public transportation is a valuable research area that will not only enhance the software's capabilities but also contribute to solving real-world transit challenges. I am fully committed to managing both the software development and the research components of this project in parallel."

doc.save("Final_Project_Proposal_Approval_Form_Filled.docx")
print("Successfully generated Final_Project_Proposal_Approval_Form_Filled.docx!")
