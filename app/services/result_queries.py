from sqlalchemy.orm import Session

from app.models.reconciliation_result import ReconciliationResult


def list_reconciliation_results(db: Session, limit: int = 100) -> list[ReconciliationResult]:
    return (
        db.query(ReconciliationResult)
        .order_by(ReconciliationResult.id.desc())
        .limit(limit)
        .all()
    )


def list_reconciliation_results_by_status(
    db: Session,
    status: str,
    limit: int = 100,
) -> list[ReconciliationResult]:
    return (
        db.query(ReconciliationResult)
        .filter(ReconciliationResult.status == status)
        .order_by(ReconciliationResult.id.desc())
        .limit(limit)
        .all()
    )


def delete_all_reconciliation_results(db: Session) -> int:
    deleted_count = db.query(ReconciliationResult).delete()
    db.commit()

    return deleted_count
