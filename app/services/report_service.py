from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "data" / "output"
REPORT_FILENAME = "reconciliation_report.csv"
REPORT_PATH = OUTPUT_DIR / REPORT_FILENAME


class ReportNotFoundError(Exception):
    """Raised when the reconciliation report file does not exist."""


def get_report_path() -> Path:
    if not REPORT_PATH.exists():
        raise ReportNotFoundError(
            "Report file not found. Run reconciliation before downloading the report."
        )

    return REPORT_PATH
