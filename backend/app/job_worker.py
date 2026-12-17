"""Run the durable local queue with python -m app.job_worker [--once]."""

import argparse
import time

from app.db.session import SessionLocal
from app.models import BackgroundJob
from app.services.v5_services import (
    recover_interrupted_jobs,
    run_background_job_bounded,
)


def process_one() -> bool:
    with SessionLocal() as db:
        owners = (
            db.query(BackgroundJob.user_id)
            .filter(BackgroundJob.status == "RUNNING")
            .distinct()
            .all()
        )
        for (owner,) in owners:
            recover_interrupted_jobs(db, owner)
        job = (
            db.query(BackgroundJob)
            .filter(BackgroundJob.status == "QUEUED")
            .order_by(BackgroundJob.id)
            .first()
        )
        if not job:
            return False
        run_background_job_bounded(db, job)
        return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    while True:
        worked = process_one()
        if args.once:
            break
        if not worked:
            time.sleep(3)
