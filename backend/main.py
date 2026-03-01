"""
Main FastAPI Application — Student Chatbot Backend.
All routes: chat, booking, OAuth, webhooks.
"""
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from models import ChatMessage, ChatResponse, BookingRequest, BookingResponse
from rag_engine import RAGEngine
from booking import BookingManager
from auth import get_auth_flow, store_credentials, get_credentials, validate_email
from database import BookingStatus
from groq import Groq

load_dotenv()

# =====================
# Initialize App
# =====================
app = FastAPI(title="Student Chatbot API", version="1.0.0")

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG engine and booking manager
rag = RAGEngine()
booking_mgr = BookingManager()

# Serve frontend — My_frontend folder
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "My_frontend"))

import mimetypes

@app.get("/static/{filename:path}")
async def serve_static(filename: str):
    file_path = os.path.join(FRONTEND_DIR, filename)
    if not os.path.exists(file_path):
        return HTMLResponse(content="Not Found", status_code=404)
    mime, _ = mimetypes.guess_type(file_path)
    if mime and mime.startswith("text"):
        with open(file_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), media_type=mime or "text/plain")
    else:
        with open(file_path, "rb") as f:
            from fastapi.responses import Response
            return Response(content=f.read(), media_type=mime or "application/octet-stream")


# =====================
# Chat Endpoint
# =====================
@app.post("/chat", response_model=ChatResponse)
async def chat(msg: ChatMessage):
    """
    Main chat endpoint.
    1. Detects crisis (suicide/self-harm)
    2. Detects intent (question vs booking)
    3. Routes to RAG engine or booking flow
    """
    # 1. Detect Crisis
    is_crisis = rag.detect_crisis(msg.message)
    if is_crisis:
        # Alert Admin
        import asyncio
        from email_service import EmailService
        email_svc = EmailService()
        admin_email = os.getenv("ADMIN_EMAIL", "yashas12001@gmail.com")
        
        # Fire and forget the email so the user doesn't wait
        asyncio.create_task(
            asyncio.to_thread(
                email_svc.send_crisis_alert_email,
                admin_email,
                msg.user_email or "Unknown Email",
                msg.user_name or "Unknown Student",
                msg.message
            )
        )
        
        # Return supportive response
        support_message = (
            "I'm so sorry you're feeling this way, but please know you're not alone. "
            "Help is available right now.\n\n"
            "📞 **AASRA (24x7 Helpline):** +91-9820466726\n"
            "📞 **Vandrevala Foundation:** +91-9999666555\n"
            "🏥 **Campus Medical Center:** Available 24/7\n\n"
            "Please reach out to someone who can support you. I've also notified the administration so they can check in on you."
        )
        return ChatResponse(reply=support_message, intent="crisis")

    # 2. Detect intent
    intent = rag.detect_intent(msg.message)

    if intent == "booking":
        return ChatResponse(
            reply="I can help you book a room! 🏫 Please provide:\n"
                  "1. Which room? (e.g., Room 101, Room 102)\n"
                  "2. What date? (e.g., 2026-03-01)\n"
                  "3. Start time? (e.g., 14:00)\n"
                  "4. End time? (e.g., 15:00)\n\n"
                  "Or use the booking form below.",
            intent="booking",
        )
    else:
        # Answer using RAG (document-based Q&A)
        answer = rag.ask(msg.message)
        return ChatResponse(reply=answer, intent="question")


# =====================
# Audio Transcription Endpoint
# =====================
@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """Accepts an audio file upload and returns the transcribed text using Groq Whisper."""
    try:
        # Read the file bytes directly
        audio_data = await file.read()
        
        # Initialize the raw Groq client
        # It automatically picks up GROQ_API_KEY from environment
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        
        # Use whisper-large-v3 for transcription
        transcription = client.audio.transcriptions.create(
            file=(file.filename, audio_data),
            model="whisper-large-v3",
            response_format="json",
            language="en"
        )
        
        return {"text": transcription.text.strip()}
    except Exception as e:
        print(f"[Error Transcribing Audio]: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


# =====================
# Booking Endpoints
# =====================
@app.post("/book-room", response_model=BookingResponse)
async def book_room(req: BookingRequest):
    """Submit a room booking request."""
    result = booking_mgr.request_booking(
        room=req.room,
        date=req.date,
        start_time=req.start_time,
        end_time=req.end_time,
        student_email=req.user_email,
        student_name=req.user_name,
    )
    return BookingResponse(**result)


@app.get("/booking/{booking_id}/approve")
async def approve_booking(booking_id: str):
    """Admin clicks Approve button in email → hits this endpoint."""
    result = booking_mgr.update_status(booking_id, BookingStatus.APPROVED)
    return HTMLResponse(f"""
    <html><body style="font-family: Arial; text-align: center; padding: 50px;">
        <h1>✅ Booking Approved!</h1>
        <p>{result['message']}</p>
        <p>The student has been notified via email.</p>
    </body></html>
    """)


@app.get("/booking/{booking_id}/decline")
async def decline_booking(booking_id: str):
    """Admin clicks Decline button in email → hits this endpoint."""
    result = booking_mgr.update_status(booking_id, BookingStatus.DECLINED)
    return HTMLResponse(f"""
    <html><body style="font-family: Arial; text-align: center; padding: 50px;">
        <h1>❌ Booking Declined</h1>
        <p>{result['message']}</p>
        <p>The student has been notified via email.</p>
    </body></html>
    """)


@app.get("/my-bookings")
async def get_my_bookings(email: str):
    """Get all bookings for a student by their email."""
    if not email:
        return JSONResponse({"error": "email is required"}, status_code=400)
    bookings = booking_mgr.get_bookings_by_email(email)
    return {"bookings": bookings}


@app.get("/booking/{booking_id}")
async def get_booking(booking_id: str):
    """Get booking status."""
    result = booking_mgr.get_booking(booking_id)
    if not result:
        return JSONResponse({"error": "Booking not found"}, status_code=404)
    return result


# =====================
# Google OAuth Endpoints
# =====================
@app.get("/auth/login")
async def login():
    """Redirect student to Google login page."""
    flow = get_auth_flow()
    auth_url, _ = flow.authorization_url(prompt="consent")
    return RedirectResponse(auth_url)


@app.get("/auth/callback")
async def auth_callback(request: Request):
    """Handle Google OAuth callback after student logs in."""
    flow = get_auth_flow()
    flow.fetch_token(authorization_response=str(request.url))
    credentials = flow.credentials

    # Get user info
    from googleapiclient.discovery import build
    user_service = build("oauth2", "v2", credentials=credentials)
    user_info = user_service.userinfo().get().execute()
    email = user_info["email"]
    name = user_info.get("name", email)

    # CHECK: Only allow BITS Pilani Goa students
    if not validate_email(email):
        return HTMLResponse("""
        <html><body style="font-family: Arial; text-align: center; padding: 50px; background: #0f0f1a; color: white;">
            <h1>🚫 Access Denied</h1>
            <p>Only <b>@goa.bits-pilani.ac.in</b> email addresses are allowed.</p>
            <p>Please sign in with your BITS Pilani Goa email.</p>
            <a href="/auth/login" style="color: #6c63ff;">Try Again</a>
        </body></html>
        """, status_code=403)

    # Store credentials
    store_credentials(email, credentials)

    # Redirect to frontend with user info
    return RedirectResponse(f"http://localhost:8080/index.html?email={email}&name={name}")


# =====================
# Health Check
# =====================
@app.get("/")
async def root():
    return {"status": "🤖 Student Chatbot is running!", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok"}
