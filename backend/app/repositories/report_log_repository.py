from app.models.report_log import ReportLog
from app.repositories.base_repository import BaseRepository


class ReportLogRepository(BaseRepository):

    def __init__(self):

        super().__init__(ReportLog)


report_log_repository = ReportLogRepository()