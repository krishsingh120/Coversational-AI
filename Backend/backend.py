import datetime as dt
from pathlib import Path
import sys
from contextlib import asynccontextmanager

# Ensure repository root is on sys.path so DB module can be imported
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from DB.database import Appointment, get_db, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure tables exist on startup
    init_db()
    yield


app = FastAPI(
    title="Hospital Appointment Voice Agent Backend",
    description="Backend API for scheduling, canceling, and listing hospital appointments.",
    version="1.0.0",
    lifespan=lifespan,
)


# --- Data Contracts (Pydantic Models) ---
class AppointmentRequest(BaseModel):
    patient_name: str
    reason: str | None = None
    start_time: dt.datetime


class AppointmentResponse(BaseModel):
    id: int
    patient_name: str
    reason: str | None = None
    start_time: dt.datetime
    canceled: bool
    created_at: dt.datetime

    model_config = {"from_attributes": True}


class CancelAppointmentRequest(BaseModel):
    patient_name: str
    date: dt.date


class CancelAppointmentResponse(BaseModel):
    canceled_count: int


class ListAppointmentRequest(BaseModel):
    date: dt.date


# --- Endpoints ---
@app.get("/")
def health_check():
    return {"status": "ok", "service": "Hospital Appointment System API"}


@app.post("/schedule_appointment/", response_model=AppointmentResponse)
def schedule_appointment(request: AppointmentRequest, db: Session = Depends(get_db)):
    patient_name = request.patient_name.strip()
    if not patient_name:
        raise HTTPException(status_code=400, detail="Patient name cannot be empty")

    new_appointment = Appointment(
        patient_name=patient_name,
        reason=request.reason.strip() if request.reason else None,
        start_time=request.start_time,
    )
    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)
    return new_appointment


@app.post("/cancel_appointment/", response_model=CancelAppointmentResponse)
def cancel_appointment(request: CancelAppointmentRequest, db: Session = Depends(get_db)):
    patient_name = request.patient_name.strip()
    if not patient_name:
        raise HTTPException(status_code=400, detail="Patient name cannot be empty")

    start_dt = dt.datetime.combine(request.date, dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)

    result = db.execute(
        select(Appointment)
        .where(Appointment.patient_name.ilike(patient_name))
        .where(Appointment.start_time >= start_dt)
        .where(Appointment.start_time < end_dt)
        .where(Appointment.canceled.is_(False))
    )

    appointments = result.scalars().all()
    if not appointments:
        raise HTTPException(
            status_code=404,
            detail=f"No matching active appointment found for '{patient_name}' on {request.date}",
        )

    for appointment in appointments:
        appointment.canceled = True

    db.commit()

    return CancelAppointmentResponse(canceled_count=len(appointments))


@app.post("/list_appointments/", response_model=list[AppointmentResponse])
def list_appointments(request: ListAppointmentRequest, db: Session = Depends(get_db)):
    start_dt = dt.datetime.combine(request.date, dt.time.min)
    end_dt = start_dt + dt.timedelta(days=1)

    result = db.execute(
        select(Appointment)
        .where(Appointment.canceled.is_(False))
        .where(Appointment.start_time >= start_dt)
        .where(Appointment.start_time < end_dt)
        .order_by(Appointment.start_time.asc())
    )

    return result.scalars().all()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("Backend.backend:app", host="127.0.0.1", port=4444, reload=True, app_dir=str(REPO_ROOT))
