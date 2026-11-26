from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.user import User


def create_export_job(db: Session, current_user: User):
    job = Job(
        type="TASK_EXPORT",
        status="QUEUED",
        requested_by=current_user.id,
        created_at=datetime.now(timezone.utc)
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job

#it allows the user to check the status of a particular job.
def get_job_by_id(db: Session, job_id, current_user: User):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.requested_by == current_user.id
        )
        .first()
    )

    return job