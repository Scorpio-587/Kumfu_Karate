"""
RAG Engine — Simplified.
Reads documents + scrapes websites, sends content directly to Groq.
No embeddings, no ChromaDB, no model downloads. Instant startup.
"""
import os
import requests
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Websites to scrape for data
COLLEGE_URLS = [
    "https://www.bits-pilani.ac.in/goa/computer-science-information-systems/",
]


class RAGEngine:
    def __init__(self, docs_dir="documents"):
        self.docs_dir = docs_dir
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.3,
        )
        self.documents_text = ""
        self._load_documents()

    def _load_documents(self):
        """Load all text files and PDFs from the documents folder."""
        if not os.path.exists(self.docs_dir):
            os.makedirs(self.docs_dir)
            print(f"Created {self.docs_dir}/ -- add your college docs here!")
            return

        all_text = []
        for root, dirs, files in os.walk(self.docs_dir):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    if file.endswith((".txt", ".md")):
                        with open(filepath, "r", encoding="utf-8") as f:
                            all_text.append(f.read())
                    elif file.endswith(".pdf"):
                        try:
                            from pypdf import PdfReader
                            reader = PdfReader(filepath)
                            for page in reader.pages:
                                text = page.extract_text()
                                if text:
                                    all_text.append(text)
                        except Exception as e:
                            print(f"Could not read PDF {file}: {e}")
                except Exception as e:
                    print(f"Error reading {file}: {e}")

        self.documents_text = "\n\n".join(all_text)
        if self.documents_text:
            print(f"[OK] Loaded {len(all_text)} documents ({len(self.documents_text)} chars)")
        else:
            print("[!] No documents found. Add files to 'documents/' folder.")

    def ask(self, question: str) -> str:
        """Answer a question using loaded documents + Groq."""
        prompt = f"""You are Campus Buddy, the official AI assistant for BITS Pilani Goa Campus, CSIS Department.
Use the college information below to answer the student's question accurately.
If the answer is not in the documents, use your general knowledge but say "Based on my general knowledge".
Be friendly, concise, and helpful. Use emojis occasionally.

=== COLLEGE INFO ===
{self.documents_text[:8000]}
=== END ===

Student's Question: {question}

Answer:"""

        try:
            response = self.llm.invoke(prompt)
            return response.content
        except Exception as e:
            return f"Sorry, I'm having trouble right now. Error: {str(e)}"

    def detect_intent(self, message: str) -> str:
        """Detect if the student wants to ask a question or book a room."""
        intent_prompt = f"""Classify this message into one category:
- "booking" if they want to book/reserve a room or check room availability
- "question" for anything else

Message: "{message}"

Reply with just one word (booking or question):"""

        try:
            response = self.llm.invoke(intent_prompt)
            intent = response.content.strip().lower()
            return "booking" if "booking" in intent else "question"
        except:
            return "question"

    def detect_crisis(self, message: str) -> bool:
        """Detect if the message indicates self-harm, suicide, or severe crisis."""
        crisis_prompt = f"""Analyze the following message from a student.
Determine if it indicates suicidal ideation, self-harm, or severe psychological distress requiring immediate human intervention.

Message: "{message}"

Reply with just one word: YES if it is a crisis/suicidal, NO if it is a normal message."""
        
        try:
            response = self.llm.invoke(crisis_prompt)
            result = response.content.strip().upper()
            return "YES" in result
        except:
            # On error, default to False so we don't accidentally block normal queries
            return False
