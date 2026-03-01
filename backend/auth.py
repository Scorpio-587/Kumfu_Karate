"""
Google OAuth 2.0 Authentication — Login with Google.
Only allows @goa.bits-pilani.ac.in email addresses.
"""
import os
from dotenv import load_dotenv
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

load_dotenv()

# Only allow BITS Pilani Goa students
ALLOWED_DOMAIN = "goa.bits-pilani.ac.in"


def validate_email(email: str) -> bool:
    """Check if email belongs to BITS Pilani Goa campus."""
    return email.lower().endswith(f"@{ALLOWED_DOMAIN}")


# OAuth scopes we need
SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/gmail.send",
]

# For hackathon: store tokens in memory (use a database in production)
token_store = {}


def get_auth_flow(redirect_uri: str = "http://localhost:8000/auth/callback") -> Flow:
    """Create Google OAuth flow."""
    # Check if credentials.json exists
    if os.path.exists("credentials.json"):
        flow = Flow.from_client_secrets_file(
            "credentials.json",
            scopes=SCOPES,
            redirect_uri=redirect_uri,
        )
    else:
        # Fallback: use environment variables
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": os.getenv("GOOGLE_CLIENT_ID"),
                    "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [redirect_uri],
                }
            },
            scopes=SCOPES,
            redirect_uri=redirect_uri,
        )
    return flow


def store_credentials(email: str, credentials: Credentials):
    """Store user credentials (in-memory for hackathon)."""
    token_store[email] = {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    }


def get_credentials(email: str) -> Credentials:
    """Retrieve stored credentials for a user."""
    if email not in token_store:
        return None
    cred_data = token_store[email]
    creds = Credentials(
        token=cred_data["token"],
        refresh_token=cred_data["refresh_token"],
        token_uri=cred_data["token_uri"],
        client_id=cred_data["client_id"],
        client_secret=cred_data["client_secret"],
        scopes=cred_data["scopes"],
    )
    # Refresh if expired
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        store_credentials(email, creds)
    return creds
