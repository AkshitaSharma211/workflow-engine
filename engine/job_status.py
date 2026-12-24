import datetime
from engine.db import SessionLocal, Job, UserJob

VALID_STATUSES = {"saved", "applied", "ignored", "none"}


def set_job_status(user_id: int, job_id: int, status: str) -> dict:
    if status not in VALID_STATUSES:
        raise ValueError("Invalid status")
    with SessionLocal() as s:
        if not s.get(Job, job_id):
            raise LookupError("Job not found")
        row = s.query(UserJob).filter_by(user_id=user_id, job_id=job_id).first()
        if status == "none":
            if row:
                s.delete(row)
        elif row:
            row.status = status
            row.updated_at = datetime.datetime.utcnow()
        else:
            s.add(UserJob(user_id=user_id, job_id=job_id, status=status))
        s.commit()
    return {"job_id": job_id, "status": status}