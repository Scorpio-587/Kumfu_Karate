# CSIS SmartAssist Chatbot

> A secure, campus-wide AI-powered conversational chatbot framework designed to provide instant, accurate responses to academic queries and enable intelligent lab and room booking.

---

##  Table of Contents

* [About the Project](#about-the-project)
* [Features](#features)
* [Frameworks and Languages](#frameworks-and-languages)
* [Getting Started](#getting-started)
  * [Prerequisites](#prerequisites)
  * [Installation](#installation)
---

##  About the Project

The CSIS SmartAssist acts as a single point of interaction for faculty, students, and administrative staff, addressing common queries such as TA form procedures, allocation timelines, bill forwarding, reimbursement workflows, academic policies, and lab access guidelines. By utilizing natural language interaction, it reduces manual communication overhead and significantly improves operational efficiency. 

---

## Features

1. **Document-Aware AI Agent:** Retrieves information from institution-approved documents (PDFs, Excel sheets, Word documents, official circulars) stored in Google Drive using semantic indexing for precise, source-grounded answers.
2. **Retrieval-Augmented Generation (RAG):** Combines document retrieval with open-source LLMs to ensure responses are accurate, explainable, and aligned with official documentation.
3. **Open-Source & Local Deployment:** The system is deployed on-premise or within a private cloud using open-source LLMs, ensuring no sensitive data is sent to external services, complying with institutional security policies.
4. **Smart Lab & Room Booking:** Integrates with Calendar allowing users to book specific labs or rooms via admin approval for the time slot. The system even permits for the booking of other labs or classroom based on need during urgent situations.
5. **Approval Workflow & Notifications:** Booking requests are emailed to the CSIS office and finalized only after administrative approval via a secure link. Automated email notifications keep users informed of status changes (approval, calendar block, or rejection with remarks) in real time.
6. **Suicide Prevention:** Will imediately inform the admin about such thing if anyone tries tallking about it to chatbot.

## Frameworks and Languages

* **Frontend:** HTML, CSS and Javascript
* **Backend:** Python
* **AI:** Grok (Can be replaced by Ollama)

---

## Getting Started

Follow these steps to get a local copy up and running.

## ✅ Requirements
- VS Code installed
- Internet connection
- Access to the provided Google Drive link

---

## 📂 Step 1 — Open Project in VS Code
1. Download or clone the project folder
2. Open VS Code
3. Click:
   File → Open Folder → Select project folder

---

## 🔑 Step 2 — Setup Environment Variables (.env)

We provide a ready-to-use .env file via Google Drive.

### Step 2.1 — Copy .env contents
1. Open the Google Drive link provided in the submission
2. Open the .env file inside Drive
3. Copy ALL contents of the file

---

### Step 2.2 — Create local .env file

Navigate to:
backend/.env.example

Now:

1. Duplicate .env.example
   - Right click → Copy → Paste in same folder
2. Rename the copied file to:
   .env

Final structure:
backend/.env

---

### Step 2.3 — Paste contents
1. Open the newly created .env
2. Paste the contents copied from Google Drive
3. Save the file

⚠️ Do NOT modify variable names  
⚠️ Only paste the provided content

---

## 🌐 Step 3 — Run Frontend (VS Code Live Server)

### Install Live Server Extension
1. Go to Extensions (left sidebar)
2. Search: Live Server
3. Install: Live Server by Ritwick Dey

---

### Start Live Server
Open:
My_frontend/index.html

Click *Go Live* (bottom right of VS Code)

---

## ⚠️ IMPORTANT STEP

After clicking Go Live:

1. Close the tab that opens automatically
2. Manually open this URL in browser:

http://localhost:5500/My_frontend/index.html

This ensures Firebase and APIs load correctly.

---

## 🧪 Step 4 — Verify Setup
You should see:
- Login screen
- Google Sign-in working
- Chat UI functional
- Booking system operational

If yes → Setup complete ✅

## ⚙️ Step 5 — Start Backend Server

After setting up .env, you need to start the backend API.

Open a terminal inside VS Code:
Terminal → New Terminal

---

### 🍎 Mac / Linux Users

Run the following commands:

bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000


---

### 🪟 Windows Users

Run the following commands:

bash
cd backend
venv\Scripts\activate
python -m uvicorn main:app --reload --port 8000


---

## ✅ Backend Running Check

If successful, you should see:


Uvicorn running on http://127.0.0.1:8000


Do NOT close this terminal while using the app.

---

## 🔗 Final Step — Open the App

Make sure:
- Backend is running
- Live Server is running

Now open in browser:

http://localhost:5500/My_frontend/index.html


---

## ❗ Troubleshooting

### API errors
Ensure:
backend/.env exists (NOT .env.example)

---

### Page not loading
Make sure Live Server is running and URL is:
http://localhost:5500/My_frontend/index.html

---

### Firebase blocked
Never open using:
file://

Always use Live Server.

---

## 🎉 You're Ready!
Frontend + Backend are now fully running locally.

