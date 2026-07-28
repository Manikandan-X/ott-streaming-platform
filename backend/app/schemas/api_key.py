from datetime import datetime


from app.schemas.base_schema import BaseSchema


class ApiKeyResponse(BaseSchema):
    api_key: str
    expires_at: datetime


class ApiKeyGenerateResponse(BaseSchema):
    message: str
    api_key: str
    expires_at: datetime