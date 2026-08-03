from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal
from app.services.report_service import report_service


scheduler = BackgroundScheduler()


def monthly_report_job():

    db = SessionLocal()

    try:

        report_service.send_reports_to_admins(
            db,
        )

    finally:

        db.close()


def start_scheduler():

    scheduler.add_job(
        monthly_report_job,
        trigger="cron",
        day=1,
        hour=0,
        minute=0,
        id="monthly_reports",
        replace_existing=True,
    )

    scheduler.start()