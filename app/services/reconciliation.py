from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from app.models.reconciliation_result import ReconciliationResult


BASE_DIR = Path(__file__).resolve().parents[2]

BANK_STATEMENT_PATH = BASE_DIR / "data" / "input" / "bank_statement.csv"
INTERNAL_PAYMENTS_PATH = BASE_DIR / "data" / "input" / "internal_payments.csv"
OUTPUT_PATH = BASE_DIR / "data" / "output" / "reconciliation_report.csv"


class ReconciliationFileError(Exception):
    """Raised when a required reconciliation input file is missing."""


class ReconciliationProcessingError(Exception):
    """Raised when reconciliation processing fails."""


def validate_input_files() -> None:
    required_files = [BANK_STATEMENT_PATH, INTERNAL_PAYMENTS_PATH]

    for file_path in required_files:
        if not file_path.exists():
            raise ReconciliationFileError(f"Required file not found: {file_path}")


def load_csv_files() -> tuple[pd.DataFrame, pd.DataFrame]:
    validate_input_files()

    try:
        bank_statement = pd.read_csv(BANK_STATEMENT_PATH)
        internal_payments = pd.read_csv(INTERNAL_PAYMENTS_PATH)
    except Exception as error:
        raise ReconciliationProcessingError(
            f"Failed to read input CSV files: {error}"
        ) from error

    return bank_statement, internal_payments


def validate_required_columns(
    bank_statement: pd.DataFrame,
    internal_payments: pd.DataFrame,
) -> None:
    required_bank_columns = {"transaction_id", "date", "description", "amount"}
    required_internal_columns = {
        "transaction_id",
        "date",
        "client_name",
        "expected_amount",
    }

    missing_bank_columns = required_bank_columns - set(bank_statement.columns)
    missing_internal_columns = required_internal_columns - set(internal_payments.columns)

    if missing_bank_columns:
        raise ReconciliationProcessingError(
            f"Missing columns in bank statement file: {sorted(missing_bank_columns)}"
        )

    if missing_internal_columns:
        raise ReconciliationProcessingError(
            f"Missing columns in internal payments file: {sorted(missing_internal_columns)}"
        )


def save_results_to_database(db: Session, results: list[dict]) -> int:
    saved_count = 0

    for item in results:
        db_result = ReconciliationResult(
            transaction_id=item["transaction_id"],
            status=item["status"],
            reason=item["reason"],
            is_duplicate=item["is_duplicate"],
            bank_amount=item["bank_amount"],
            expected_amount=item["expected_amount"],
        )

        db.add(db_result)
        saved_count += 1

    db.commit()

    return saved_count


def reconcile_transactions(db: Session | None = None) -> dict:
    try:
        bank_statement, internal_payments = load_csv_files()
        validate_required_columns(bank_statement, internal_payments)

        duplicated_transactions = bank_statement[
            bank_statement.duplicated(subset=["transaction_id"], keep=False)
        ].copy()

        merged_data = pd.merge(
            bank_statement,
            internal_payments,
            on="transaction_id",
            how="outer",
            suffixes=("_bank", "_internal"),
            indicator=True,
        )

        results = []

        for _, row in merged_data.iterrows():
            transaction_id = row["transaction_id"]

            bank_amount = row.get("amount")
            expected_amount = row.get("expected_amount")
            merge_status = row["_merge"]

            if merge_status == "both":
                if float(bank_amount) == float(expected_amount):
                    status = "matched"
                    reason = "Bank amount matches internal expected amount."
                else:
                    status = "amount_mismatch"
                    reason = "Bank amount is different from internal expected amount."

            elif merge_status == "left_only":
                status = "missing_internal_payment"
                reason = "Transaction exists in bank statement but not in internal payments."

            else:
                status = "missing_bank_transaction"
                reason = "Transaction exists in internal payments but not in bank statement."

            is_duplicate = (
                transaction_id in duplicated_transactions["transaction_id"].values
            )

            results.append(
                {
                    "transaction_id": transaction_id,
                    "status": status,
                    "reason": reason,
                    "is_duplicate": bool(is_duplicate),
                    "bank_amount": None if pd.isna(bank_amount) else float(bank_amount),
                    "expected_amount": None
                    if pd.isna(expected_amount)
                    else float(expected_amount),
                }
            )

        report = pd.DataFrame(results)

        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        report.to_csv(OUTPUT_PATH, index=False)

        saved_to_database = 0

        if db is not None:
            saved_to_database = save_results_to_database(db=db, results=results)

        summary = {
            "total_transactions_checked": len(report),
            "matched": int((report["status"] == "matched").sum()),
            "amount_mismatch": int((report["status"] == "amount_mismatch").sum()),
            "missing_internal_payment": int(
                (report["status"] == "missing_internal_payment").sum()
            ),
            "missing_bank_transaction": int(
                (report["status"] == "missing_bank_transaction").sum()
            ),
            "duplicates_found": int(report["is_duplicate"].sum()),
            "saved_to_database": saved_to_database,
            "report_path": str(OUTPUT_PATH),
        }

        return {
            "summary": summary,
            "results": results,
        }

    except ReconciliationFileError:
        raise

    except ReconciliationProcessingError:
        raise

    except Exception as error:
        raise ReconciliationProcessingError(
            f"Unexpected reconciliation error: {error}"
        ) from error
