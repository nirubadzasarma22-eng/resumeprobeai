import urllib.request
import zlib
import base64
import os

diagrams = {
    "arch.png": """@startuml
scale 2
skinparam componentStyle uml2
node "Frontend Interface" as UI
node "FastAPI Server" as Server {
  component "Document Parser" as Parser
  component "Chat Router" as Router
}
database "SQLite" as DB
cloud "Google Gemini AI" as Gemini

UI --> Server : JSON Requests
Server --> Parser : PDF Bytes
Parser --> DB : Extracted Skills
Server --> Router : User Prompt
Router --> Gemini : Injected Context
Gemini --> Router : AI Response
Router --> UI : Final Answer
@enduml""",

    "flow.png": """@startuml
scale 2
start
:User Uploads Resume;
:PyMuPDF Extracts Text;
:spaCy Finds Entities;
if (Skills Found?) then (yes)
  :Save to SQLite;
else (no)
  :Flag as Missing;
endif
:User Asks Question;
:Inject Context to Gemini;
:Return Answer;
stop
@enduml""",

    "class.png": """@startuml
scale 2
class ChatMessage {
  +role: String
  +content: String
}
class ChatRequest {
  +message: String
  +history: List<ChatMessage>
  +resume_data: Dict
}
class DocumentProcessor {
  +extract_text()
  +parse_resume()
}
class ChatEngine {
  +detect_intent()
  +build_response()
}
ChatRequest "1" *-- "*" ChatMessage
DocumentProcessor --> ChatEngine : Context
@enduml""",

    "usecase.png": """@startuml
scale 2
left to right direction
actor Candidate as c
actor Recruiter as r
package "ResumeProbe AI" {
  usecase "Upload Resume" as UC1
  usecase "Generate Questions" as UC2
  usecase "Ask ATS Score" as UC3
  usecase "Parse Document" as UC4
}
c --> UC1
c --> UC3
r --> UC1
r --> UC2
UC1 ..> UC4 : <<include>>
@enduml"""
}

for name, text in diagrams.items():
    hex_str = text.encode('utf-8').hex()
    url = f"http://www.plantuml.com/plantuml/png/~h{hex_str}"
    print(f"Fetching High-Res {name}...")
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            with open(name, 'wb') as f:
                f.write(response.read())
        print(f"Saved {name}")
    except Exception as e:
        print(f"Error fetching {name}: {e}")
