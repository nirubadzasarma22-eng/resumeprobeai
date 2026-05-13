import sqlite3
import os

DB_PATH = "../recruit_ai.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Jobs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            requirements TEXT,
            salary TEXT,
            location TEXT
        )
    ''')
    
    # Learned Facts Table (ML memory element)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS learned_facts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            fact TEXT
        )
    ''')
    
    # Conversation Logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Seed Jobs if empty
    cursor.execute("SELECT COUNT(*) FROM jobs")
    if cursor.fetchone()[0] == 0:
        seed_jobs = [
            ("Software Engineer", "TechCorp", "python, javascript, react", "$80k-$120k", "Remote (USA/Global)"),
            ("Data Scientist", "DataGen", "python, machine learning, sql", "$90k-$130k", "New York, USA"),
            ("DevOps Engineer", "CloudNet", "aws, docker, kubernetes", "$100k-$140k", "London, UK"),
            ("Frontend Developer", "WebSys", "html, css, react, typescript", "$70k-$100k", "Berlin, Germany"),
            ("AI Researcher", "BrainLabs", "python, pytorch, deep learning", "$110k-$160k", "Toronto, Canada"),
            ("Full Stack Developer", "AppForge", "javascript, node.js, react, mongodb", "$75k-$115k", "Bangalore, India"),
            ("Systems Analyst", "GlobalIT", "sql, java, linux", "$65k-$95k", "Singapore, Singapore"),
            ("ML Engineer", "VisionAI", "python, computer vision, tensorflow", "$95k-$145k", "Sydney, Australia")
        ]
        cursor.executemany("INSERT INTO jobs (title, company, requirements, salary, location) VALUES (?, ?, ?, ?, ?)", seed_jobs)
        
    conn.commit()
    conn.close()

def save_chat_log(session_id: str, role: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO chat_logs (session_id, role, content) VALUES (?, ?, ?)", (session_id, role, content))
    conn.commit()
    conn.close()

def save_learned_fact(session_id: str, fact: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO learned_facts (session_id, fact) VALUES (?, ?)", (session_id, fact))
    conn.commit()
    conn.close()

def get_learned_facts(session_id: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT fact FROM learned_facts WHERE session_id = ?", (session_id,))
    facts = [row[0] for row in cursor.fetchall()]
    conn.close()
    return facts

def search_jobs(skills: list):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT title, company, requirements, salary, location FROM jobs")
    all_jobs = cursor.fetchall()
    conn.close()
    
    matched_jobs = []
    skill_lower = [s.lower() for s in skills]
    for job in all_jobs:
        reqs = job[2].lower()
        match_count = sum(1 for s in skill_lower if s in reqs)
        if match_count > 0:
            matched_jobs.append({"job": job, "matches": match_count})
            
    matched_jobs.sort(key=lambda x: x["matches"], reverse=True)
    return [m["job"] for m in matched_jobs[:3]]

if __name__ == "__main__":
    init_db()
