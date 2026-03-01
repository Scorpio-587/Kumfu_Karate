"""
Google Calendar Service — Check room availability.
"""
import os
from datetime import datetime
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

ROOM_CALENDARS = {
    "Room 101": os.getenv("ROOM_101_CALENDAR_ID", "primary"),
    "Room 102": os.getenv("ROOM_102_CALENDAR_ID", "primary"),
}


class CalendarService:
    def __init__(self, credentials: Credentials):
        self.service = build("calendar", "v3", credentials=credentials)

    def is_room_free(self, room_name: str, date: str, start_time: str, end_time: str) -> bool:
        """
        Check if a room is free during the given time slot.

        Args:
            room_name: e.g. "Room 101"
            date: e.g. "2026-03-01"
            start_time: e.g. "14:00"
            end_time: e.g. "15:00"

        Returns:
            True if room is free, False if busy
        """
        calendar_id = ROOM_CALENDARS.get(room_name, "primary")

        # Build ISO format datetime strings
        time_min = f"{date}T{start_time}:00+05:30"  # IST timezone
        time_max = f"{date}T{end_time}:00+05:30"

        try:
            events = self.service.events().list(
                calendarId=calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy="startTime",
            ).execute()

            items = events.get("items", [])
            return len(items) == 0  # Free if no events
        except Exception as e:
            print(f"Calendar API error: {e}")
            return True  # Assume free on error (for hackathon demo)

    def get_available_rooms(self, date: str, start_time: str, end_time: str) -> list:
        """Return list of rooms that are free during the given time slot."""
        available = []
        for room_name in ROOM_CALENDARS:
            if self.is_room_free(room_name, date, start_time, end_time):
                available.append(room_name)
        return available

    def create_booking_event(self, room_name: str, date: str, start_time: str,
                              end_time: str, student_name: str):
        """Create a calendar event for an approved booking."""
        calendar_id = ROOM_CALENDARS.get(room_name, "primary")
        event = {
            "summary": f"Room Booked: {room_name} — {student_name}",
            "start": {
                "dateTime": f"{date}T{start_time}:00+05:30",
                "timeZone": "Asia/Kolkata",
            },
            "end": {
                "dateTime": f"{date}T{end_time}:00+05:30",
                "timeZone": "Asia/Kolkata",
            },
        }
        self.service.events().insert(calendarId=calendar_id, body=event).execute()
