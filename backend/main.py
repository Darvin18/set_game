from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.api.routes_game import router as game_router
from backend.api.routes_score import initialize_leaderboard, router as score_router

@asynccontextmanager
async def lifespan(application: FastAPI):
    initialize_leaderboard(application.state.leaderboard_path)
    yield


app = FastAPI(title="SET Game", lifespan=lifespan)
app.state.leaderboard_path = Path(__file__).resolve().parent.parent / "leaderboard.db"
app.include_router(game_router, prefix="/api")
app.include_router(score_router, prefix="/api")

frontend_path = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend_path), name="assets")
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
