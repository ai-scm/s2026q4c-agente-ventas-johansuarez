import re
import unicodedata
from pathlib import Path
from uuid import uuid4

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = BASE_DIR / "outputs"

def create_output_path(
    filename: str,
    extension: str,
    folder: str,
) -> Path:

    allowed_formats = {
        "files": {".csv", ".xlsx"},
        "charts": {".png"},
    }

    if extension not in allowed_formats.get(folder, set()):
        raise ValueError("Invalid output format.")

    filename = filename.strip()

    if filename.lower().endswith(extension):
        filename = filename[:-len(extension)]

    filename = (
        unicodedata.normalize("NFKD", filename)
        .encode("ascii", "ignore")
        .decode("ascii")
    )

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        filename,
    ).strip("_").lower()

    if not safe_name:
        safe_name = "result"

    safe_name = safe_name[:80]

    output_folder = OUTPUT_DIR / folder
    output_folder.mkdir(parents=True, exist_ok=True)

    unique_id = uuid4().hex[:8]

    return output_folder / (
        f"{safe_name}_{unique_id}{extension}"
    )