# -*- coding: utf-8 -*-
"""
Email Service - Send booking emails via Gmail SMTP.
Uses Gmail App Password (no OAuth needed).

Setup:
1. Go to https://myaccount.google.com/apppasswords
2. Create an App Password for "Mail"
3. Put it in .env as GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from dotenv import load_dotenv

load_dotenv()

GMAIL_USER     = os.getenv("GMAIL_USER", os.getenv("ADMIN_EMAIL", ""))
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")


def _send(to: str, subject: str, html: str):
    """Send an HTML email via Gmail SMTP with full UTF-8 support."""
    if not GMAIL_PASSWORD:
        print("[EMAIL] No GMAIL_APP_PASSWORD set -- skipping email send.")
        print(f"[EMAIL] Would have sent to {to}: {subject}")
        return

    msg = MIMEMultipart("alternative")
    msg["From"]    = GMAIL_USER
    msg["To"]      = to
    msg["Subject"] = Header(subject, "utf-8")
    msg.attach(MIMEText(html, "html", "utf-8"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_PASSWORD)
            server.sendmail(GMAIL_USER, to, msg.as_bytes())
        print(f"[EMAIL] Sent to {to}")
    except Exception as e:
        print(f"[EMAIL] Failed to send email: {e}")


class EmailService:
    """Send booking-related emails to admin and students."""

    def send_approval_email(self, admin_email: str, student_name: str,
                            student_email: str, room: str, date: str,
                            start_time: str, end_time: str,
                            booking_id: str, server_url: str):
        """Send HTML email to admin with Approve / Decline buttons."""
        time_slot = f"{date} from {start_time} to {end_time}"
        subject   = f"Room Booking Request: {room} by {student_name}"

        html = f"""<!DOCTYPE html>
<html>
<body style="font-family: 'Segoe UI', Arial, sans-serif; background:#f4f4f4; padding:20px;">
    <div style="max-width:520px; margin:0 auto; background:white; border-radius:12px;
                padding:30px; box-shadow:0 2px 10px rgba(0,0,0,0.1);">
        <h2 style="color:#333; margin-top:0;">Room Booking Request</h2>
        <hr style="border:none; border-top:1px solid #eee;">
        <table style="width:100%; margin:20px 0; border-collapse:collapse;">
            <tr><td style="color:#888; padding:8px 0; width:90px;">Student</td>
                <td style="font-weight:bold;">{student_name}</td></tr>
            <tr><td style="color:#888; padding:8px 0;">Email</td>
                <td>{student_email}</td></tr>
            <tr><td style="color:#888; padding:8px 0;">Room</td>
                <td style="font-weight:bold;">{room}</td></tr>
            <tr><td style="color:#888; padding:8px 0;">Time</td>
                <td style="font-weight:bold;">{time_slot}</td></tr>
        </table>
        <hr style="border:none; border-top:1px solid #eee;">
        <div style="text-align:center; margin-top:25px;">
            <a href="{server_url}/booking/{booking_id}/approve"
               style="background:#4CAF50; color:white; padding:14px 32px;
                      text-decoration:none; font-size:16px; border-radius:8px;
                      display:inline-block; margin:6px; font-weight:bold;">
                Approve
            </a>
            <a href="{server_url}/booking/{booking_id}/decline"
               style="background:#f44336; color:white; padding:14px 32px;
                      text-decoration:none; font-size:16px; border-radius:8px;
                      display:inline-block; margin:6px; font-weight:bold;">
                Decline
            </a>
        </div>
        <p style="color:#999; font-size:12px; text-align:center; margin-top:20px;">
            Automated email from CSIS SmartAssist Room Booking System.
        </p>
    </div>
</body>
</html>"""
        _send(admin_email, subject, html)

    def send_status_email(self, student_email: str, room: str, date: str,
                          start_time: str, end_time: str, status: str):
        """Notify student that their booking was approved or declined."""
        label   = "Approved" if status == "approved" else "Declined"
        color   = "#4CAF50" if status == "approved" else "#f44336"
        message = ("Your booking is confirmed! Please arrive on time." if status == "approved"
                   else "Unfortunately your booking was declined. Please try a different time.")
        subject = f"Booking {label}: {room} on {date}"

        html = f"""<!DOCTYPE html>
<html>
<body style="font-family: 'Segoe UI', Arial, sans-serif; background:#f4f4f4; padding:20px;">
    <div style="max-width:480px; margin:0 auto; background:white; border-radius:12px;
                padding:30px; box-shadow:0 2px 10px rgba(0,0,0,0.1);">
        <h2 style="color:{color}; margin-top:0;">Booking {label}</h2>
        <p style="color:#555;">{message}</p>
        <table style="width:100%; margin:20px 0; border-collapse:collapse;">
            <tr><td style="color:#888; padding:6px 0; width:80px;">Room</td>
                <td style="font-weight:bold;">{room}</td></tr>
            <tr><td style="color:#888; padding:6px 0;">Date</td>
                <td>{date}</td></tr>
            <tr><td style="color:#888; padding:6px 0;">Time</td>
                <td>{start_time} - {end_time}</td></tr>
        </table>
        <p style="color:#999; font-size:12px; margin-top:20px;">
            Automated email from CSIS SmartAssist Room Booking System.
        </p>
    </div>
</body>
</html>"""
        _send(student_email, subject, html)

    def send_booking_received_email(self, student_email: str, student_name: str,
                                    room: str, date: str, start_time: str,
                                    end_time: str, booking_id: str):
        """Notify student that their booking request has been received and is pending approval."""
        subject = f"Booking Request Received: {room} on {date}"

        html = f"""<!DOCTYPE html>
<html>
<body style="font-family: 'Segoe UI', Arial, sans-serif; background:#f4f4f4; padding:20px;">
    <div style="max-width:480px; margin:0 auto; background:white; border-radius:12px;
                padding:30px; box-shadow:0 2px 10px rgba(0,0,0,0.1);">
        <h2 style="color:#3b82f6; margin-top:0;">Booking Request Received</h2>
        <p style="color:#555;">Hi {student_name}, your booking request has been submitted and is pending admin approval. You will receive another email once it is reviewed.</p>
        <table style="width:100%; margin:20px 0; border-collapse:collapse;">
            <tr><td style="color:#888; padding:6px 0; width:100px;">Booking ID</td>
                <td style="font-weight:bold; font-family:monospace;">{booking_id}</td></tr>
            <tr><td style="color:#888; padding:6px 0;">Room</td>
                <td style="font-weight:bold;">{room}</td></tr>
            <tr><td style="color:#888; padding:6px 0;">Date</td>
                <td>{date}</td></tr>
            <tr><td style="color:#888; padding:6px 0;">Time</td>
                <td>{start_time} - {end_time}</td></tr>
            <tr><td style="color:#888; padding:6px 0;">Status</td>
                <td style="color:#f59e0b; font-weight:bold;">Pending Approval</td></tr>
        </table>
        <p style="color:#999; font-size:12px; margin-top:20px;">
            Automated email from CSIS SmartAssist Room Booking System.
        </p>
    </div>
</body>
</html>"""
        _send(student_email, subject, html)

    def send_crisis_alert_email(self, admin_email: str, student_email: str,
                                student_name: str, message: str):
        """Send an urgent URGENT alert to the admin if a student expresses severe distress."""
        subject = f"🚨 URGENT: CRISIS ALERT from {student_name}"

        html = f"""<!DOCTYPE html>
<html>
<body style="font-family: 'Segoe UI', Arial, sans-serif; background:#fef2f2; padding:20px;">
    <div style="max-width:520px; margin:0 auto; background:white; border-radius:12px;
                padding:30px; border-left: 6px solid #dc2626; box-shadow:0 4px 15px rgba(220,38,38,0.15);">
        <h2 style="color:#dc2626; margin-top:0;">🚨 URGENT: Crisis Alert</h2>
        <p style="color:#333; font-weight:bold;">A student's message has been flagged for severe distress, potential self-harm, or suicidal ideation.</p>
        <p style="color:#555;">Please review this immediately and take appropriate action according to campus protocols.</p>
        
        <div style="background:#f9fafb; border: 1px solid #e5e7eb; padding: 15px; border-radius: 8px; margin: 20px 0;">
            <p style="margin:0 0 10px 0;"><strong style="color:#888;">Student:</strong> {student_name}</p>
            <p style="margin:0 0 10px 0;"><strong style="color:#888;">Email:</strong> {student_email}</p>
            <p style="margin:0;"><strong style="color:#888;">Message Sent:</strong></p>
            <blockquote style="margin:10px 0 0 0; padding:10px; background:#fee2e2; border-left:4px solid #ef4444; color:#991b1b; font-style:italic;">
                "{message}"
            </blockquote>
        </div>
        
        <p style="color:#999; font-size:12px; margin-top:20px; border-top: 1px solid #eee; padding-top: 15px;">
            Automated alert from CSIS SmartAssist AI System. DO NOT IGNORE.
        </p>
    </div>
</body>
</html>"""
        _send(admin_email, subject, html)

