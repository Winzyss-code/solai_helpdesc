from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .db import init_db
from .routers import tickets, ai, monitor, ingest, auth, kb

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Backend is running"}


app.include_router(auth.router)
app.include_router(tickets.router)
app.include_router(ai.router)
app.include_router(monitor.router)
app.include_router(ingest.router)
app.include_router(kb.router)


