"""
Booking Manager — Handles room booking logic.
Creates bookings, sends approval emails, updates status.
"""
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv
from database import SessionLocal, Booking, BookingStatus
from email_service import EmailService

load_dotenv()

email_service = EmailService()


class BookingManager:
    def request_booking(self, room: str, date: str, start_time: str,
                        end_time: str, student_email: str, student_name: str) -> dict:
        """
        Process a room booking request:
        1. Create a pending booking in database
        2. Send approval email to admin
        """
        # Create booking in database
        booking_id = str(uuid.uuid4())[:8]
        db = SessionLocal()
        try:
            booking = Booking(
                id=booking_id,
                student_email=student_email,
                student_name=student_name,
                room=room,
                date=date,
                start_time=start_time,
                end_time=end_time,
                status=BookingStatus.PENDING,
                created_at=datetime.now(),
            )
            db.add(booking)
            db.commit()
        finally:
            db.close()

        # Send approval email to admin
        admin_email = os.getenv("ADMIN_EMAIL", "")
        server_url  = os.getenv("SERVER_URL", "http://localhost:8000")
        try:
            email_service.send_approval_email(
                admin_email=admin_email,
                student_name=student_name,
                student_email=student_email,
                room=room,
                date=date,
                start_time=start_time,
                end_time=end_time,
                booking_id=booking_id,
                server_url=server_url,
            )
        except Exception as e:
            print(f"[BOOKING] Admin email failed: {e}")

        # Also notify the student that their request was received
        try:
            email_service.send_booking_received_email(
                student_email=student_email,
                student_name=student_name,
                room=room,
                date=date,
                start_time=start_time,
                end_time=end_time,
                booking_id=booking_id,
            )
        except Exception as e:
            print(f"[BOOKING] Student confirmation email failed: {e}")

        return {
            "booking_id": booking_id,
            "status": "pending",
            "message": f"Booking request sent! {room} on {date} from {start_time} to {end_time}. Waiting for admin approval at {admin_email}.",
        }


    def update_status(self, booking_id: str, new_status: str) -> dict:
        """Update booking status (called when admin clicks Approve/Decline)."""
        db = SessionLocal()
        try:
            booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not booking:
                return {"message": "Booking not found", "status": "error"}

            booking.status = new_status
            db.commit()

            # Notify student via email
            try:
                email_service.send_status_email(
                    booking.student_email, booking.room, booking.date,
                    booking.start_time, booking.end_time, new_status,
                )
            except Exception as e:
                print(f"[BOOKING] Status email failed: {e}")

            status_text = "approved!" if new_status == BookingStatus.APPROVED else "declined."
            return {
                "message": f"Booking {booking_id} has been {status_text}",
                "status": new_status,
            }
        finally:
            db.close()

    def get_bookings_by_email(self, email: str) -> list:
        """Get all bookings for a student by email, newest first."""
        db = SessionLocal()
        try:
            bookings = db.query(Booking).filter(
                Booking.student_email == email
            ).order_by(Booking.created_at.desc()).all()
            return [
                {
                    "id": b.id,
                    "room": b.room,
                    "date": b.date,
                    "start_time": b.start_time,
                    "end_time": b.end_time,
                    "status": b.status,
                }
                for b in bookings
            ]
        finally:
            db.close()

    def get_booking(self, booking_id: str) -> dict:
        """Get booking details."""
        db = SessionLocal()
        try:
            booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not booking:
                return None
            return {
                "id": booking.id,
                "student": booking.student_name,
                "room": booking.room,
                "date": booking.date,
                "time": f"{booking.start_time} - {booking.end_time}",
                "status": booking.status,
            }
        finally:
            db.close()
