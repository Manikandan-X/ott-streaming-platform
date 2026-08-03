from sqlalchemy.orm import Session
from app.utils.csv_export import csv_export
from app.utils.pdf_export import pdf_export
from app.models.report_log import ReportLog

from app.repositories.report_repository import (
    report_repository,
)
from pathlib import Path

from app.repositories.user_repository import (
    user_repository,
)

from app.utils.email_sender import (
    email_sender,
)

class ReportService:

    # ---------------------------------------
    # Monthly Revenue Report
    # ---------------------------------------

    def get_monthly_revenue(
        self,
        db: Session,
    ):

        return report_repository.get_monthly_revenue(
            db,
        )

    # ---------------------------------------
    # Subscription Summary
    # ---------------------------------------

    def get_subscription_summary(
        self,
        db: Session,
    ):

        return report_repository.get_subscription_summary(
            db,
        )

    # ---------------------------------------
    # Plan Distribution
    # ---------------------------------------

    def get_plan_distribution(
        self,
        db: Session,
    ):

        return report_repository.get_plan_distribution(
            db,
        )

    def export_csv(
        self,
        db: Session,
    ):

        monthly = report_repository.get_monthly_revenue(
            db,
        )

        summary = report_repository.get_subscription_summary(
            db,
        )

        plans = report_repository.get_plan_distribution(
            db,
        )

        headers = [
            "Section",
            "Item",
            "Value",
        ]

        rows = []

        # -------------------------
        # Revenue
        # -------------------------

        for item in monthly:

            rows.append(
                [
                    "Monthly Revenue",
                    f"Month {int(item.month)}",
                    item.revenue,
                ]
            )

        # -------------------------
        # Summary
        # -------------------------

        rows.append(
            [
                "",
                "",
                "",
            ]
        )

        rows.append(
            [
                "Subscriptions",
                "Active",
                summary["active"],
            ]
        )

        rows.append(
            [
                "Subscriptions",
                "Paused",
                summary["paused"],
            ]
        )

        rows.append(
            [
                "Subscriptions",
                "Cancelled",
                summary["cancelled"],
            ]
        )

        rows.append(
            [
                "Subscriptions",
                "Expired",
                summary["expired"],
            ]
        )

        # -------------------------
        # Plans
        # -------------------------

        rows.append(
            [
                "",
                "",
                "",
            ]
        )

        for item in plans:

            rows.append(
                [
                    "Plan Distribution",
                    item.plan_name,
                    item.total_users,
                ]
            )

        return csv_export.export(
            headers,
            rows,
        )
        
    def export_pdf(
        self,
        db: Session,
    ):

        monthly = report_repository.get_monthly_revenue(
            db,
        )

        summary = report_repository.get_subscription_summary(
            db,
        )

        plans = report_repository.get_plan_distribution(
            db,
        )

        return pdf_export.export(
            monthly,
            summary,
            plans,
        )
        
    def generate_report_files(
        self,
        db: Session,
    ):

        reports_folder = Path("reports")

        reports_folder.mkdir(
            exist_ok=True,
        )

        # -------------------------
        # CSV
        # -------------------------

        csv_file = self.export_csv(
            db,
        )

        csv_path = (
            reports_folder
            / "monthly_report.csv"
        )

        with open(
            csv_path,
            "w",
            encoding="utf-8",
        ) as file:

            file.write(
                csv_file.getvalue(),
            )

        # -------------------------
        # PDF
        # -------------------------

        pdf_file = self.export_pdf(
            db,
        )

        pdf_path = (
            reports_folder
            / "monthly_report.pdf"
        )

        with open(
            pdf_path,
            "wb",
        ) as file:

            file.write(
                pdf_file.read(),
            )

        return (
            str(csv_path),
            str(pdf_path),
        )
        
    def send_reports_to_admins(
        self,
        db: Session,
    ):

        admins = user_repository.get_admins(
            db,
        )

        csv_path, pdf_path = self.generate_report_files(
            db,
        )

        for admin in admins:

            try:

                email_sender.send_email(
                    receiver_email=admin.email,
                    subject="Monthly OTT Report",
                    body="Monthly reports are attached.",
                    attachments=[
                        csv_path,
                        pdf_path,
                    ],
                )

                report_log = ReportLog(
                    report_name="Monthly Report",
                    status="SENT",
                    sent_to=admin.email,
                    is_success=True,
                )

            except Exception:

                report_log = ReportLog(
                    report_name="Monthly Report",
                    status="FAILED",
                    sent_to=admin.email,
                    is_success=False,
                )

            db.add(
                report_log,
            )

        db.commit()

        return {
            "message": "Reports emailed successfully.",
        }
            

report_service = ReportService()