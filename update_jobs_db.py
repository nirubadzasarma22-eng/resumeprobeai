import sqlite3
import os

DB_PATH = "recruit_ai.db"

def update_jobs():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Delete existing jobs to re-seed with better locations
    cursor.execute("DELETE FROM jobs")
    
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
    print("Jobs table updated successfully with countries and locations.")

if __name__ == "__main__":
    update_jobs()
