import csv
from io import StringIO


class CSVExport:

    def export(
        self,
        headers: list[str],
        rows: list[list],
    ):

        output = StringIO()

        writer = csv.writer(
            output,
        )

        writer.writerow(
            headers,
        )

        writer.writerows(
            rows,
        )

        output.seek(
            0,
        )

        return output


csv_export = CSVExport()