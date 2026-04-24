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
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db, test_database_connection
from app.core.init_db import init_database
from app.services.file_upload import (
    BANK_STATEMENT_FILENAME,
    INTERNAL_PAYMENTS_FILENAME,
    InvalidFileError,
    save_uploaded_file,
)
from app.services.reconciliation import (
    ReconciliationFileError,
    ReconciliationProcessingError,
    reconcile_transactions,
)
from app.services.report_service import (
    REPORT_FILENAME,
    ReportNotFoundError,
    get_report_path,
)
from app.services.result_queries import (
    delete_all_reconciliation_results,
    list_reconciliation_results,
    list_reconciliation_results_by_status,
)


router = APIRouter(prefix="/api", tags=["AutoBank"])


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "autobank-reconciliation-bot",
    }


@router.get("/db-health")
def database_health_check():
    is_connected = test_database_connection()

    if not is_connected:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed.",
        )

    return {
        "status": "healthy",
        "database": "connected",
        "service": "postgresql",
    }


@router.post("/init-db")
def initialize_database():
    try:
        init_database()

        return {
            "message": "Database tables created successfully.",
            "tables": ["reconciliation_results"],
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initialize database: {error}",
        ) from error


@router.post("/upload/bank-statement")
async def upload_bank_statement(file: UploadFile = File(...)):
    try:
        saved_path = await save_uploaded_file(
            file=file,
            destination_filename=BANK_STATEMENT_FILENAME,
        )

        return {
            "message": "Bank statement file uploaded successfully.",
            "filename": BANK_STATEMENT_FILENAME,
            "saved_path": saved_path,
        }

    except InvalidFileError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/upload/internal-payments")
async def upload_internal_payments(file: UploadFile = File(...)):
    try:
        saved_path = await save_uploaded_file(
            file=file,
            destination_filename=INTERNAL_PAYMENTS_FILENAME,
        )

        return {
            "message": "Internal payments file uploaded successfully.",
            "filename": INTERNAL_PAYMENTS_FILENAME,
            "saved_path": saved_path,
        }

    except InvalidFileError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/reconcile")
def run_reconciliation(db: Session = Depends(get_db)):
    try:
        result = reconcile_transactions(db=db)

        return {
            "message": "Financial reconciliation completed and saved successfully.",
            "summary": result["summary"],
            "results": result["results"],
        }

    except ReconciliationFileError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    except ReconciliationProcessingError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@router.get("/reports/download")
def download_reconciliation_report():
    try:
        report_path = get_report_path()

        return FileResponse(
            path=report_path,
            filename=REPORT_FILENAME,
            media_type="text/csv",
        )

    except ReportNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/results")
def get_reconciliation_results(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    results = list_reconciliation_results(db=db, limit=limit)

    return {
        "total_returned": len(results),
        "results": results,
    }


@router.get("/results/status/{status}")
def get_reconciliation_results_by_status(
    status: str,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    allowed_statuses = {
        "matched",
        "amount_mismatch",
        "missing_internal_payment",
        "missing_bank_transaction",
    }

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Allowed values: {sorted(allowed_statuses)}",
        )

    results = list_reconciliation_results_by_status(
        db=db,
        status=status,
        limit=limit,
    )

    return {
        "status_filter": status,
        "total_returned": len(results),
        "results": results,
    }


@router.delete("/results")
def delete_reconciliation_results(db: Session = Depends(get_db)):
    deleted_count = delete_all_reconciliation_results(db=db)

    return {
        "message": "Reconciliation history deleted successfully.",
        "deleted_records": deleted_count,
    }
