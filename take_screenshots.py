from playwright.sync_api import sync_playwright
import time

def take_screenshots():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        print("Navigating to local site...")
        page.goto('http://localhost:8000')
        page.wait_for_timeout(2000)
        
        # 1. Screenshot of the Main Upload Page
        print("Taking Home Page Screenshot...")
        page.screenshot(path='test_home.png', full_page=True)
        
        # 2. Simulate Upload (Since backend mocked, we can just unhide the dashboard to take a screenshot)
        # Using JS to force unhide the dashboard to simulate a successful scan
        print("Simulating Dashboard...")
        page.evaluate("""
            document.getElementById('uploadSection').classList.add('hidden');
            document.getElementById('dashboardSection').classList.remove('hidden');
            document.getElementById('candidateName').innerText = 'John Doe';
            document.getElementById('candidateEmail').innerText = 'john@example.com';
            document.getElementById('candidatePhone').innerText = '+1 234 567 8900';
            document.getElementById('atsScoreNum').innerText = '85';
            document.getElementById('atsGrade').innerText = 'Excellent Match';
            document.getElementById('atsGrade').style.color = '#10b981';
            
            // Mock Skills
            const skillsDiv = document.getElementById('skillsContainer');
            skillsDiv.innerHTML = '<span class="skill-tag">Python</span><span class="skill-tag">React</span><span class="skill-tag">FastAPI</span>';
            
            // Mock Chat Initial
            const chatDiv = document.getElementById('chatMessages');
            chatDiv.innerHTML = '<div class="message bot"><div class="msg-content">Hello! I am ResumeProbe AI. I have analyzed John Doe\\'s resume. What would you like to know?</div></div>';
        """)
        page.wait_for_timeout(1000)
        
        print("Taking Dashboard Screenshot...")
        page.screenshot(path='test_dashboard.png', full_page=True)
        
        # 3. Simulate a Chat interaction
        print("Simulating Chat Interaction...")
        page.evaluate("""
            const chatDiv = document.getElementById('chatMessages');
            chatDiv.innerHTML += '<div class="message user"><div class="msg-content">Generate interview questions</div></div>';
            chatDiv.innerHTML += '<div class="message bot"><div class="msg-content">Based on the skills (Python, React, FastAPI), here are 3 technical questions:<br><br>1. Can you explain the dependency injection system in FastAPI?<br>2. How does React handle state management?<br>3. Explain decorators in Python.</div></div>';
        """)
        page.wait_for_timeout(500)
        
        print("Taking Chat Interaction Screenshot...")
        page.screenshot(path='test_chat.png', full_page=False)

        browser.close()
        print("All screenshots captured!")

if __name__ == "__main__":
    take_screenshots()
