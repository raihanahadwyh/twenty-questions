import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import current_player, get_db, get_store
from api.errors import ApiError
from api.schemas import TextIn
from api.tables import Game, GameLine, Player, now
from twenty import rules
from twenty.game import Store, public_view
from twenty.llm import LLMError

router = APIRouter(prefix="/games")


def history_of(db: Session, game: Game):
    rows = db.scalars(select(GameLine).where(GameLine.game_id == game.id).order_by(GameLine.sequence)).all()
    return [{"who": row.who, "text": row.text} for row in rows]


def to_view(db: Session, game: Game):
    values = {"history": history_of(db, game), "used": game.used, "hinted": game.hinted, "status": game.status}
    return public_view(game.id, game.secret_id, values)


def owned(db: Session, player: Player, game_id: uuid.UUID, lock: bool = False):
    query = select(Game).where(Game.id == game_id, Game.player_id == player.id)
    game = db.scalar(query.with_for_update() if lock else query)
    if not game:
        raise ApiError(404, "Game not found.", "GAME_NOT_FOUND")
    return game


def game_list(db: Session, player: Player, limit: int, offset: int, status: str | None):
    query = select(Game).where(Game.player_id == player.id)
    if status:
        query = query.where(Game.status == status)
    games = db.scalars(query.order_by(Game.started_at.desc()).limit(max(1, min(limit, 100))).offset(max(0, offset))).all()
    return [{
        "game_id": str(g.id), "category": g.category, "status": g.status, "used": g.used, "score": g.score,
        "started_at": g.started_at.isoformat(), "completed_at": g.completed_at.isoformat() if g.completed_at else None,
        "answer": rules.BY_ID[g.secret_id]["name"] if g.status in ("won", "lost") else None,
    } for g in games]


def save(db: Session, game: Game, values: dict):
    saved = len(history_of(db, game))
    for number, line in enumerate(values["history"][saved:], start=saved):
        db.add(GameLine(game_id=game.id, sequence=number, who=line["who"], text=line["text"]))
    game.used = values.get("used", game.used)
    game.hinted = bool(values.get("hinted", game.hinted))
    if values.get("status") in ("won", "lost"):
        game.status = values["status"]
        game.score = rules.score(game.status, game.used)
        game.completed_at = now()
    db.commit()


def move(db: Session, store: Store, player: Player, game_id: uuid.UUID, turn: dict):
    game = owned(db, player, game_id, lock=True)
    if game.status != "active":
        raise ApiError(409, "This game is over. Start a new one.", "GAME_OVER")
    try:
        values = store.play(game.id, game.secret_id, turn)
    except rules.BadMove as error:
        raise ApiError(422 if error.code == "BAD_INPUT" else 409, str(error), error.code)
    except LLMError as error:
        raise ApiError(503, str(error), "HOST_UNAVAILABLE")
    save(db, game, values)
    return to_view(db, game)


@router.post("", status_code=201)
def start(player: Player = Depends(current_player), db: Session = Depends(get_db)):
    secret = rules.BY_ID[rules.pick_secret()]
    game = Game(player_id=player.id, secret_id=secret["id"], category=secret["category"])
    db.add(game)
    db.commit()
    return to_view(db, game)


@router.get("")
def list_games(limit: int = 20, offset: int = 0, status: str | None = None,
               player: Player = Depends(current_player), db: Session = Depends(get_db)):
    return game_list(db, player, limit, offset, status)


@router.get("/latest")
def latest(player: Player = Depends(current_player), db: Session = Depends(get_db)):
    game = db.scalar(select(Game).where(Game.player_id == player.id).order_by(Game.started_at.desc()).limit(1))
    return to_view(db, game) if game else None


@router.get("/{game_id}")
def one(game_id: uuid.UUID, player: Player = Depends(current_player), db: Session = Depends(get_db)):
    return to_view(db, owned(db, player, game_id))


@router.post("/{game_id}/ask")
def ask(game_id: uuid.UUID, body: TextIn, player: Player = Depends(current_player),
        db: Session = Depends(get_db), store: Store = Depends(get_store)):
    return move(db, store, player, game_id, {"action": "ask", "text": body.text})


@router.post("/{game_id}/guess")
def guess(game_id: uuid.UUID, body: TextIn, player: Player = Depends(current_player),
          db: Session = Depends(get_db), store: Store = Depends(get_store)):
    return move(db, store, player, game_id, {"action": "guess", "text": body.text})


@router.post("/{game_id}/hint")
def hint(game_id: uuid.UUID, player: Player = Depends(current_player),
         db: Session = Depends(get_db), store: Store = Depends(get_store)):
    return move(db, store, player, game_id, {"action": "hint"})


@router.post("/{game_id}/abandon")
def abandon(game_id: uuid.UUID, player: Player = Depends(current_player), db: Session = Depends(get_db)):
    game = owned(db, player, game_id, lock=True)
    if game.status != "active":
        raise ApiError(409, "This game is already finished.", "GAME_OVER")
    game.status = "abandoned"
    game.completed_at = now()
    db.commit()
    return to_view(db, game)
