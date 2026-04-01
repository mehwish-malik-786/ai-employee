# 🤖 AI Employee System

### Personal AI Employee Hackathon 0: Building Autonomous FTEs

An autonomous AI system that:
- Monitors task folders
- Generates AI-powered execution plans
- Performs web automation
- Logs and manages workflow automatically

---

## ⚙️ Features

✅ Folder-based workflow  
Needs_Action → Plans → Done  

✅ AI Planning (Gemini API + fallback mode)  
✅ Web Automation (Playwright scraping)  
✅ Continuous monitoring (60s loop)  
✅ Logging system  
✅ JSON + Text outputs  

---

## 📦 Setup

```bash
git clone <your-repo>
cd ai-employee

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium