from fastapi import FastAPI

app = FastAPI(
    title="AI Invoice Auditing Engine",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "version": "0.1.0"}
