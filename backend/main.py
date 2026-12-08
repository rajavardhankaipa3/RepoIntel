
import os
import secrets

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.api.routes import router

app = FastAPI(
    title="RepoIntel API",
    description="AI-powered codebase intelligence",
    version="1.1.0"
)

API_TOKEN = os.getenv("REPOINTEL_API_TOKEN", "")


@app.middleware("http")
async def authenticate_request(request: Request, call_next):

    if API_TOKEN and request.url.path != "/api/health":

        supplied_token = request.headers.get(
            "X-API-Key", ""
        )

        if not secrets.compare_digest(
            supplied_token, API_TOKEN
        ):
            return JSONResponse(
                status_code=401,
                content={"detail": "Unauthorized"}
            )

    return await call_next(request)


app.include_router(router)


@app.get("/")
def root():

    return {
        "name": "RepoIntel API",
        "version": "1.1.0",
        "status": "running"
    }
