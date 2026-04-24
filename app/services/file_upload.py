from pathlib import Path

from fastapi import UploadFile


BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_DIR = BASE_DIR / "data" / "input"

BANK_STATEMENT_FILENAME = "bank_statement.csv"
INTERNAL_PAYMENTS_FILENAME = "internal_payments.csv"


class InvalidFileError(Exception):
    """Raised when uploaded file is invalid."""


def validate_csv_file(file: UploadFile) -> None:
    if not file.filename:
        raise InvalidFileError("File must have a valid filename.")

    if not file.filename.endswith(".csv"):
        raise InvalidFileError("Only CSV files are allowed.")


async def save_uploaded_file(file: UploadFile, destination_filename: str) -> str:
    validate_csv_file(file)

    INPUT_DIR.mkdir(parents=True, exist_ok=True)

    destination_path = INPUT_DIR / destination_filename
    content = await file.read()

    if not content:
        raise InvalidFileError("Uploaded file is empty.")

    with open(destination_path, "wb") as output_file:
        output_file.write(content)

    return str(destination_path)
