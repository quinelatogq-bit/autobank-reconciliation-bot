from app.core.database import Base, engine
from app.models import ReconciliationResult

def init_database() -> None:
    Base.metadata.create_all(bind=engine)
