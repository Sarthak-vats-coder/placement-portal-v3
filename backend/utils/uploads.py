from pathlib import Path
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}


def validate_document(upload, field_name):
    if upload is None or not upload.filename:
        raise ValueError(f"No {field_name} file provided.")
    filename = secure_filename(upload.filename)
    if "." not in filename:
        raise ValueError("Only PDF, DOC, and DOCX files are allowed.")
    extension = filename.rsplit(".", 1)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Only PDF, DOC, and DOCX files are allowed.")

    signature = upload.stream.read(8)
    upload.stream.seek(0)
    valid = (
        (extension == "pdf" and signature.startswith(b"%PDF-"))
        or (extension == "doc" and signature == bytes.fromhex("D0CF11E0A1B11AE1"))
    )
    if extension == "docx":
        try:
            with ZipFile(upload.stream) as document:
                names = set(document.namelist())
                valid = {"[Content_Types].xml", "word/document.xml"}.issubset(names)
                valid = valid and not any(name.endswith("vbaProject.bin") for name in names)
        except (BadZipFile, OSError):
            valid = False
        finally:
            upload.stream.seek(0)
    if not valid:
        raise ValueError("The uploaded file content does not match its document type.")
    return extension


def save_document(upload, folder, extension, prefix):
    directory = Path(folder)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{prefix}_{uuid4().hex}.{extension}"
    path = directory / filename
    upload.save(path)
    return filename


def remove_document(folder, filename):
    if filename and Path(filename).name == filename:
        (Path(folder) / filename).unlink(missing_ok=True)
