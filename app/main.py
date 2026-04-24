from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="AutoBank Reconciliation Bot",
    description="API for automating financial reconciliation between bank statements and internal payments.",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "AutoBank Reconciliation Bot API is running",
        "status": "online",
        "docs": "/docs",
    }


app.include_router(router)
