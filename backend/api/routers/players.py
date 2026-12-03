from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.deps import current_player, get_db
from api.errors import ApiError
from api.routers.auth import me, username_taken
from api.routers.games import game_list
from api.routers.leaderboard import board_rows
from api.schemas import UsernameIn
from api.tables import Game, Player

router = APIRouter(prefix="/players")


@router.get("/me")
def profile(player: Player = Depends(current_player)):
    return me(player)


@router.patch("/me")
def rename(body: UsernameIn, player: Player = Depends(current_player), db: Session = Depends(get_db)):
    if username_taken(db, body.username, ignore=player):
        raise ApiError(409, "That username is taken.", "USERNAME_TAKEN")
    row = db.get(Player, player.id)
    row.username = body.username
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "That username is taken.", "USERNAME_TAKEN")
    return me(row)


@router.get("/me/stats")
def stats(player: Player = Depends(current_player), db: Session = Depends(get_db)):
    mine = next((row for row in board_rows(db) if row["player_id"] == player.player_code), None)
    counts = dict(db.execute(
        select(Game.status, func.count()).where(Game.player_id == player.id).group_by(Game.status)).all())
    played = mine["games_played"] if mine else 0
    wins = mine["wins"] if mine else 0
    return {
        "games_played": played, "wins": wins, "losses": played - wins,
        "abandoned": counts.get("abandoned", 0), "active": counts.get("active", 0),
        "win_rate": mine["win_rate"] if mine else 0, "avg_moves": mine["avg_moves"] if mine else None,
        "points": mine["points"] if mine else 0, "rank": mine["rank"] if mine else None,
    }


@router.get("/me/games")
def my_games(limit: int = 20, offset: int = 0, status: str | None = None,
             player: Player = Depends(current_player), db: Session = Depends(get_db)):
    return game_list(db, player, limit, offset, status)
