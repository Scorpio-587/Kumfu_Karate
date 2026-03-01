# CSIS SmartAssist Chatbot

> A secure, campus-wide AI-powered conversational chatbot framework designed to provide instant, accurate responses to academic queries and enable intelligent lab and room booking.

---

##  Table of Contents

* [About the Project](#about-the-project)
* [Features](#features)
* [Built With](#built-with)
* [Getting Started](#getting-started)
  * [Prerequisites](#prerequisites)
  * [Installation](#installation)
* [Usage](#usage)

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

## 🛠 Getting Started

Follow these steps to get a local copy up and running.

### Prerequisites

List the software, packages, or tools the user needs to install before they can run your project.
* npm
  ```sh
  npm install npm@latest -g
