from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth, sessions, journal, analytics, users, goals, bible
from pydantic import ConfigDict

app = FastAPI(
    title="Quiet Time App API",
    description="Backend API for the Quiet Time App",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth.router, prefix="/api/v1")
app.include_router(sessions.router, prefix="/api/v1")
app.include_router(journal.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(goals.router, prefix="/api/v1")
app.include_router(bible.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Quiet Time App Backend is running."}
