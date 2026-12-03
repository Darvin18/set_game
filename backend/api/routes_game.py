from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, StrictInt

from backend.game.rules import find_sets
from backend.game.session import GameSession

router = APIRouter()
sessions: dict[str, GameSession] = {}


@router.get("/health", summary="Health check")
def health():
    return {"status": "ok"}


@router.post("/game/new")
async def new_game():
    session = GameSession()
    game_id = uuid4().hex
    sessions[game_id] = session

    return {
        "game_id": game_id,
        "board": session.board_json(),
        "deck_left": session.deck.cards_left,
        "score": session.score,
    }


class SetSelection(BaseModel):
    indices: tuple[StrictInt, StrictInt, StrictInt]


def get_session(game_id: str) -> GameSession:
    try:
        return sessions[game_id]
    except KeyError:
        raise HTTPException(status_code=404, detail="Game not found") from None


@router.get("/game/{game_id}")
async def game_state(game_id: str):
    session = get_session(game_id)
    return {
        "board": session.board_json(),
        "deck_left": session.deck.cards_left,
        "score": session.score,
        "sets_on_board": len(find_sets(session.board)),
        "game_over": session.game_over,
    }


@router.post("/game/{game_id}/check")
async def check_set(game_id: str, selection: SetSelection):
    session = get_session(game_id)
    if not session.check_set(*selection.indices):
        return {"valid": False, "score": session.score}

    return {
        "valid": True,
        "score": session.score,
        "board": session.board_json(),
        "deck_left": session.deck.cards_left,
        "game_over": session.game_over,
    }


@router.post("/game/{game_id}/hint")
async def hint(game_id: str):
    return {"indices": get_session(game_id).hint()}


@router.post("/game/{game_id}/add3")
async def add_three(game_id: str):
    session = get_session(game_id)
    try:
        session.add_three()
    except ValueError:
        raise HTTPException(status_code=400, detail="Cannot add cards") from None

    return {"board": session.board_json(), "deck_left": session.deck.cards_left}
