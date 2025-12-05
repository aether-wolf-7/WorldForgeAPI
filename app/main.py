from fastapi import FastAPI
from app.api import routes
from app.database import init_db

app = FastAPI(
    title="World Generation API",
    description="Backend system for AI-powered world generation and event management",
    version="0.1.0"
)

@app.on_event("startup")
async def startup_event():
    await init_db()

app.include_router(routes.router, prefix="/api", tags=["world"])

@app.get("/")
async def root():
    return {"message": "World Generation API", "version": "0.1.0"}


