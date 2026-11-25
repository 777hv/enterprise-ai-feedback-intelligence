from fastapi import FastAPI

app = FastAPI(title="Enterprise AI Feedback Intelligence")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
