import docx

doc_path = 'Final_Project_Proposal_Approval_Form (3).docx'
doc = docx.Document(doc_path)

# Data to fill
data = {
    "Project Topic:": "Online Smart Library with AI-Powered Recommendation System",
    "Brief description about your project:": """This project proposes a cloud-based 'Online Smart Library' that revolutionizes how readers interact with digital and physical book catalogs. Unlike traditional Library Management Systems (LMS) that only track inventory, this system acts as a personalized digital librarian. It features an advanced Recommendation Engine utilizing Collaborative Filtering and Natural Language Processing (NLP). By analyzing a user's reading history, search queries, and book synopses, the system intelligently suggests highly relevant literature. 

Key features include:
1. AI Recommendation Engine: Suggests books based on user behavior and semantic text analysis of book descriptions.
2. Smart Search: Allows users to search for books by describing the plot or theme, rather than just exact titles.
3. Automated Content Categorization: Uses machine learning to auto-tag new book entries.
4. User Dashboard: Provides reading analytics, progress tracking, and peer reviews.
5. Cloud Infrastructure: Ensures high availability and cross-device synchronization.""",
    "Uniqueness of the project:\n\nYour Contribution to achieve the uniqueness:": """Uniqueness of the project:
Most existing library systems are purely transactional databases (issue/return tracking) with basic keyword search. The uniqueness of this project lies in its Cognitive Recommendation Engine. By combining User-Based Collaborative Filtering with Content-Based NLP (analyzing the semantic meaning of the book's abstract), the system can recommend books even if they have zero prior user reviews (solving the 'cold start' problem). Furthermore, the semantic search allows users to find books by typing vague concepts like 'a story about a wizard in a school' instead of needing the exact title.

Your Contribution to achieve the uniqueness:
1. Algorithm Design: I will personally design and implement the hybrid recommendation algorithm using Python and machine learning libraries (like Scikit-learn/Transformers).
2. Backend Architecture: Developing a robust RESTful API using FastAPI/Node.js to handle complex search queries efficiently.
3. NLP Integration: Implementing TF-IDF and vector embeddings for semantic search capabilities.
4. Full-Stack Development: Building a highly responsive, modern UI/UX using React or Next.js to display the personalized feeds seamlessly."""
}

for table in doc.tables:
    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            text = cell.text.strip()
            
            # Fill Project Topic (Assume it's in the cell next to the label)
            if "Project Topic:" in text and len(text) < 20:
                # Append to the same cell if it's merged or find the next cell
                if j + 1 < len(row.cells):
                    row.cells[j+1].text = data["Project Topic:"]
                else:
                    cell.text = cell.text + " " + data["Project Topic:"]
            
            # Fill Brief Description
            if "Brief description about your project:" in text:
                # The description usually goes in the row below it
                if i + 1 < len(table.rows):
                    table.rows[i+1].cells[0].text = data["Brief description about your project:"]
            
            # Fill Uniqueness
            if "Uniqueness of the project:" in text:
                cell.text = data["Uniqueness of the project:\n\nYour Contribution to achieve the uniqueness:"]

# Let's save a new copy
doc.save('Filled_Project_Proposal_Library.docx')
print("Saved Filled_Project_Proposal_Library.docx")
