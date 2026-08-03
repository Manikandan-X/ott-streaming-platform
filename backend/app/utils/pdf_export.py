from io import BytesIO

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.platypus import SimpleDocTemplate
from reportlab.platypus import Spacer


class PDFExport:

    def export(
        self,
        monthly_revenue,
        subscription_summary,
        plan_distribution,
    ):

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
        )

        styles = getSampleStyleSheet()

        elements = []

        # ---------------------------------------
        # Title
        # ---------------------------------------

        elements.append(
            Paragraph(
                "OTT Streaming Platform Report",
                styles["Heading1"],
            )
        )

        elements.append(
            Spacer(
                1,
                20,
            )
        )

        # ---------------------------------------
        # Monthly Revenue
        # ---------------------------------------

        elements.append(
            Paragraph(
                "Monthly Revenue",
                styles["Heading2"],
            )
        )

        for item in monthly_revenue:

            elements.append(
                Paragraph(
                    f"Month {int(item.month)} : ₹{item.revenue}",
                    styles["Normal"],
                )
            )

        elements.append(
            Spacer(
                1,
                20,
            )
        )

        # ---------------------------------------
        # Subscription Summary
        # ---------------------------------------

        elements.append(
            Paragraph(
                "Subscription Summary",
                styles["Heading2"],
            )
        )

        elements.append(
            Paragraph(
                f"Active : {subscription_summary['active']}",
                styles["Normal"],
            )
        )

        elements.append(
            Paragraph(
                f"Paused : {subscription_summary['paused']}",
                styles["Normal"],
            )
        )

        elements.append(
            Paragraph(
                f"Cancelled : {subscription_summary['cancelled']}",
                styles["Normal"],
            )
        )

        elements.append(
            Paragraph(
                f"Expired : {subscription_summary['expired']}",
                styles["Normal"],
            )
        )

        elements.append(
            Spacer(
                1,
                20,
            )
        )

        # ---------------------------------------
        # Plan Distribution
        # ---------------------------------------

        elements.append(
            Paragraph(
                "Plan Distribution",
                styles["Heading2"],
            )
        )

        for item in plan_distribution:

            elements.append(
                Paragraph(
                    f"{item.plan_name} : {item.total_users} Users",
                    styles["Normal"],
                )
            )

        document.build(
            elements,
        )

        buffer.seek(
            0,
        )

        return buffer


pdf_export = PDFExport()