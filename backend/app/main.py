from fastapi import FastAPI

app = FastAPI(title="SwiftRoute Intake Workbench")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
