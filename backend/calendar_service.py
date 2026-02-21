import os
import json
import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def get_calendar_service():
    sa_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    if not sa_json:
        raise RuntimeError(
            "Missing environment variable GOOGLE_SERVICE_ACCOUNT_JSON. "
            "Add it in Render -> Environment Variables."
        )

    try:
        service_account_info = json.loads(sa_json)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            "GOOGLE_SERVICE_ACCOUNT_JSON is not valid JSON. "
            "Make sure you pasted the full JSON file content into Render."
        ) from e

    credentials = service_account.Credentials.from_service_account_info(
        service_account_info,
        scopes=SCOPES,
    )

    return build("calendar", "v3", credentials=credentials)


def _parse_datetime(date_str: str, time_str: str) -> datetime.datetime:
    """
    Accepts:
    - date_str: YYYY-MM-DD
    - time_str: HH:MM or HH:MM:SS
    """
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.datetime.strptime(f"{date_str} {time_str}", fmt)
        except ValueError:
            continue
    raise ValueError("Invalid date/time format. Use YYYY-MM-DD and HH:MM (or HH:MM:SS).")


def create_event(name, meeting_title, date_str, time_str):
    service = get_calendar_service()

    calendar_id = os.getenv("CALENDAR_ID")
    if not calendar_id:
        raise RuntimeError(
            "Missing environment variable CALENDAR_ID. "
            "Set it in Render (example: kaniruddha16@gmail.com)."
        )

    start_datetime = _parse_datetime(date_str, time_str)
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

    created_event = service.events().insert(calendarId=calendar_id, body=event).execute()
    return created_event.get("htmlLink")