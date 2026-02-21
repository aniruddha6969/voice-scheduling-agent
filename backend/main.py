from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.calendar_service import create_event
app = FastAPI()

# Allow browser frontend to call backend (local demo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for demo only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MeetingRequest(BaseModel):
    name: str
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    title: str | None = None

@app.get("/")
def home():
    return {"message": "Voice Scheduling Agent Backend Running"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/schedule")
def schedule_meeting(request: MeetingRequest):
    try:
        event_link = create_event(
            name=request.name,
            meeting_title=request.title,
            date_str=request.date,
            time_str=request.time,
        )
        return {"message": "Meeting scheduled successfully", "event_link": event_link}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
