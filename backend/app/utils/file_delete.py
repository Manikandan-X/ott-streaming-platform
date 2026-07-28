from pathlib import Path


def delete_file(
    file_path: str | None,
) -> None:

    if not file_path:
        return

    path = Path(file_path)

    if path.exists():
        path.unlink()