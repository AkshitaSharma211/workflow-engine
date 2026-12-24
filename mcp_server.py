import datetime
import os
from mcp.server.fastmcp import FastMCP
from sqlalchemy import select
from engine.db import SessionLocal, Job, User, UserJob
from engine.job_status import set_job_status

mcp = FastMCP("job-tracker")


@mcp.tool()
def search_jobs(keyword: str = "", company: str = "", location: str = "",
                days: int = 7, limit: int = 20) -> list[dict]:
    """Search stored job postings. keyword matches the job title,
    company and location match by substring, days limits results to jobs
    the tracker first found in the last N days."""
    since = datetime.datetime.utcnow() - datetime.timedelta(days=days)
    with SessionLocal() as db:
        q = select(Job).where(Job.is_open == True, Job.first_seen >= since)
        if keyword:
            q = q.where(Job.title.ilike(f"%{keyword}%"))
        if company:
            q = q.where(Job.company.ilike(f"%{company}%"))
        if location:
            q = q.where(Job.location.ilike(f"%{location}%"))
        rows = db.scalars(q.order_by(Job.first_seen.desc()).limit(limit)).all()
        return [
            {
                "id": j.id,
                "title": j.title,
                "company": j.company,
                "location": j.location,
                "url": j.url,
                "source": j.source,
                "first_seen": j.first_seen.isoformat(),
            }
            for j in rows
        ]

@mcp.tool()
def mark_applied(job_id: int) -> str:
    """Mark a job as applied for the current user.
    job_id is the 'id' field returned by search_jobs."""
    with SessionLocal() as db:
        uid = _current_user_id(db)
    try:
        set_job_status(uid, job_id, "applied")
    except LookupError:
        return f"No job with id {job_id}"
    return f"Marked job {job_id} as applied"

if __name__ == "__main__":
    mcp.run()