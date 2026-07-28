from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.content import ContentResponse
from app.services.content_service import content_service

router = APIRouter(
    prefix="/content",
    tags=["Content"],
)


@router.get(
    "/",
    response_model=list[ContentResponse],
)
def get_all_content(
    db: Session = Depends(get_db),
):
    return content_service.get_all(db)


@router.get(
    "/movies",
    response_model=list[ContentResponse],
)
def get_movies(
    db: Session = Depends(get_db),
):
    return content_service.get_movies(db)


@router.get(
    "/series",
    response_model=list[ContentResponse],
)
def get_series(
    db: Session = Depends(get_db),
):
    return content_service.get_series(db)


@router.get(
    "/music",
    response_model=list[ContentResponse],
)
def get_music(
    db: Session = Depends(get_db),
):
    return content_service.get_music(db)


@router.get(
    "/featured",
    response_model=list[ContentResponse],
)
def get_featured(
    db: Session = Depends(get_db),
):
    return content_service.get_featured(db)


@router.get(
    "/trending",
    response_model=list[ContentResponse],
)
def get_trending(
    db: Session = Depends(get_db),
):
    return content_service.get_trending(db)


@router.get(
    "/search",
    response_model=list[ContentResponse],
)
def search_content(
    keyword: str = Query(...),
    db: Session = Depends(get_db),
):
    return content_service.search(
        db,
        keyword,
    )


@router.get(
    "/category/{category_id}",
    response_model=list[ContentResponse],
)
def get_by_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    return content_service.get_by_category(
        db,
        category_id,
    )


@router.get(
    "/{content_id}",
    response_model=ContentResponse,
)
def get_content_by_id(
    content_id: int,
    db: Session = Depends(get_db),
):
    return content_service.get_by_id(
        db,
        content_id,
    )