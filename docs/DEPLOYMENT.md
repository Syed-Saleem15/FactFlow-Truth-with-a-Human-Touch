# 🚀 FactFlow Deployment Guide

This document explains how to set up and deploy the **FactFlow backend** safely and securely.

---

## 🧩 1️⃣ Prerequisites

Before you begin, make sure you have:

- **Python 3.9+**
- **pip 25+**
- **Git**
- (Optional) Account on **Render**, **Railway**, or **Replit** for cloud deployment

---

## ⚙️ 2️⃣ Local Setup

### Step 1: Clone the Repository
```bash
git clone https://github.com/<your-username>/factflow.git
cd factflow/backend
Step 2: Create a Virtual Environment
bash
Copy code
python -m venv venv
Step 3: Activate the Virtual Environment
Windows:

bash
Copy code
venv\Scripts\activate
Mac/Linux:

bash
Copy code
source venv/bin/activate
Step 4: Install Dependencies
bash
Copy code
pip install -r requirements.txt
Step 5: Configure Environment Variables
Create a new file named .env inside the backend/ folder and add:

ini
Copy code
SERPAPI_API_KEY=your_serpapi_key_here
OPENAI_API_KEY=your_openai_key_here
SECRET_KEY=your_flask_secret_key_here
⚠️ Important: Add .env to .gitignore so it’s never uploaded to GitHub.

🧠 3️⃣ Run the Server Locally
Start your Flask server:

bash
Copy code
python app.py
Then open your browser and visit:

cpp
Copy code
http://127.0.0.1:5000/
☁️ 4️⃣ Deploying to Render (Free Cloud Hosting)
Step 1: Push Code to GitHub
bash
Copy code
git add .
git commit -m "Deploy FactFlow backend"
git push origin main
Step 2: Go to https://render.com
Create a new Web Service

Connect your GitHub repository

Choose your branch (e.g., main)

Runtime → Python 3

Start Command:

nginx
Copy code
gunicorn app:app
Under Environment → Environment Variables, add:

ini
Copy code
SERPAPI_API_KEY=your_serpapi_key_here
OPENAI_API_KEY=your_openai_key_here
SECRET_KEY=your_flask_secret_key_here
Click Deploy — Render will build and host your app.

🧱 5️⃣ Optional: Deploy on Replit or Railway
Replit
Upload your code and .env file

Set Python as your language

Start with:

bash
Copy code
flask run --host=0.0.0.0 --port=8080
Replit auto-generates a public URL.

Railway
Create a new project → Deploy from GitHub

Add environment variables in the Variables tab

Railway auto-detects Flask and deploys it automatically.

🔒 6️⃣ Security Tips
❌ Never commit .env or API keys to GitHub

🔑 Regenerate API keys if exposed

🧱 Use HTTPS for deployed services

🔁 Rotate API keys periodically

🧩 Use .gitignore to hide sensitive folders:

bash
Copy code
venv/
__pycache__/
.env
✅ 7️⃣ Verify Deployment
Once deployed, check your app’s health endpoint:

arduino
Copy code
https://yourapp.onrender.com/api/health
You should see:

json
Copy code
{
  "status": "running",
  "version": "1.0.0"
}
👨‍💻 Author
Syed Saleem
Backend Developer — FactFlow Project
📍 Bengaluru, India
🔗 LinkedIn
🔗 GitHub