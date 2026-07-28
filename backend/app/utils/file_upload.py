import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


BASE_UPLOAD_DIR = Path("app/uploads")


def save_upload_file(
    upload_file: UploadFile,
    folder: str,
) -> str:

    upload_dir = BASE_UPLOAD_DIR / folder

    upload_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    extension = Path(
        upload_file.filename or "",
    ).suffix

    filename = f"{uuid4().hex}{extension}"

    file_path = upload_dir / filename

    with open(
        file_path,
        "wb",
    ) as buffer:

        shutil.copyfileobj(
            upload_file.file,
            buffer,
        )

    return str(file_path).replace(
        "\\",
        "/",
    )