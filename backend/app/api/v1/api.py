from fastapi import APIRouter

from app.api.v1.routers.auth import router as auth_router
from app.api.v1.routers.subscription import router as subscription_router
from app.api.v1.routers.api_key import router as api_key_router
from app.api.v1.routers.content import router as content_router
from app.api.v1.routers.admin import router as admin_router
from app.api.v1.routers.streaming import router as streaming_router
from app.api.v1.routers.favorite import router as favorite_router
from app.api.v1.routers.watch_history import router as watch_history_router
from app.api.v1.routers.profile import router as profile_router
from app.api.v1.routers.payment import router as payment_router
from app.api.v1.routers.report import router as report_router


api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(subscription_router)
api_router.include_router(api_key_router)
api_router.include_router(content_router)
api_router.include_router(admin_router)
api_router.include_router(streaming_router)
api_router.include_router(favorite_router)
api_router.include_router(watch_history_router)
api_router.include_router(profile_router)
api_router.include_router(payment_router)
api_router.include_router(report_router)