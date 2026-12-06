from fastapi import FastAPI

from feedback_intelligence.import_routes import router as import_router
from feedback_intelligence.dashboard_routes import router as dashboard_router
from feedback_intelligence.query_routes import router as query_router

app = FastAPI(title="Enterprise AI Feedback Intelligence")
app.include_router(import_router)
app.include_router(dashboard_router)
app.include_router(query_router)

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
