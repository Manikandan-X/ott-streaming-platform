from app.models.content import Content
from app.repositories.base_repository import BaseRepository


class StreamingRepository(BaseRepository[Content]):

    def __init__(self):
        super().__init__(Content)


streaming_repository = StreamingRepository()