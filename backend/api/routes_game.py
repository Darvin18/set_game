from uuid import uuid4

from fastapi import APIRouter

from backend.game.session import GameSession

router = APIRouter()
sessions: dict[str, GameSession] = {}


@router.get("/health", summary="Health check")
def health():
    return {"status": "ok"}


@router.post("/game/new")
def new_game():
    session = GameSession()
    game_id = uuid4().hex
    sessions[game_id] = session

    return {
        "game_id": game_id,
        "board": session.board_json(),
        "deck_left": session.deck.cards_left,
        "score": session.score,
    }
