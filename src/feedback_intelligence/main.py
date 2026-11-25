from fastapi import FastAPI

from feedback_intelligence.import_routes import router as import_router

app = FastAPI(title="Enterprise AI Feedback Intelligence")
app.include_router(import_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
