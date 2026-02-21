import os
import json
import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def get_calendar_service():
    service_account_info = json.loads(
        os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]
    )

    credentials = service_account.Credentials.from_service_account_info(
        service_account_info,
        scopes=SCOPES,
    )

    return build("calendar", "v3", credentials=credentials)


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
        calendarId=os.environ["CALENDAR_ID"],
        body=event
    ).execute()

    return created_event.get("htmlLink")