from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String


from app.core.database import Base


class ReconciliationResult(Base):
    __tablename__ = "reconciliation_results"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, index=True, nullable=False)
    status = Column(String, index=True, nullable=False)
    reason = Column(String, nullable=False)
    is_duplicate = Column(Boolean, default=False)
    bank_amount = Column(Float, nullable=True)
    expected_amount = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
