# -*- coding: utf-8 -*-
"""Quick test: send a real booking approval email."""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
load_dotenv()

from email_service import EmailService
svc = EmailService()
svc.send_approval_email(
    admin_email='hackenza60@gmail.com',
    student_name='Test Student',
    student_email='test@goa.bits-pilani.ac.in',
    room='Room 101',
    date='2026-03-02',
    start_time='10:00',
    end_time='11:00',
    booking_id='test-xyz',
    server_url='http://localhost:8000'
)
print("Done.")
