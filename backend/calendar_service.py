import datetime
from pathlib import Path

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]

BASE_DIR = Path(__file__).resolve().parent
TOKEN_PATH = BASE_DIR / "token.json"


def get_calendar_service():
    creds = None

    # Load token if it exists
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_PATH), SCOPES
        )

    # Refresh token if expired
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_PATH.write_text(creds.to_json())

    # If still invalid, raise error
    if not creds or not creds.valid:
        raise Exception(
            "User not authenticated. Please authenticate first to generate token.json."
        )

    return build("calendar", "v3", credentials=creds)


def create_event(name, meeting_title, date_str, time_str):
    service = get_calendar_service()

    try:
        start_datetime = datetime.datetime.strptime(
            f"{date_str} {time_str}", "%Y-%m-%d %H:%M"
        )
    except ValueError:
        raise ValueError("Invalid date/time format. Use YYYY-MM-DD and HH:MM")

    end_datetime = start_datetime + datetime.timedelta(hours=1)

    event = {
        "summary": meeting_title if meeting_title else f"Meeting with {name}",
        "description": f"Scheduled by {name}",
        "start": {
            "dateTime": start_datetime.isoformat(),
            "timeZone": "Europe/London",
        },
        "end": {
            "dateTime": end_datetime.isoformat(),
            "timeZone": "Europe/London",
        },
    }

    created_event = service.events().insert(
        calendarId="primary",
        body=event
    ).execute()

    return created_event.get("htmlLink")
