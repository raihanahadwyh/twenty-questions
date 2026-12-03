from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from api.deps import current_player, get_db
from api.tables import Game, Player

router = APIRouter(prefix="/leaderboard")


def board_rows(db: Session):
    points = func.coalesce(func.sum(Game.score), 0)
    wins = func.count(case((Game.status == "won", 1)))
    avg_moves = func.avg(case((Game.status == "won", Game.used)))
    query = (
        select(Player.player_code, Player.username, func.count(Game.id), wins, points, avg_moves)
        .join(Game, Game.player_id == Player.id)
        .where(Game.status.in_(["won", "lost"]))
        .group_by(Player.id)
        .order_by(points.desc(), wins.desc(), avg_moves.asc().nulls_last(), Player.created_at.asc(), Player.id)
    )
    rows = []
    for rank, (code, name, played, won, total, avg) in enumerate(db.execute(query).all(), start=1):
        rows.append({
            "rank": rank, "player_id": code, "username": name, "games_played": played, "wins": won,
            "win_rate": round(100 * won / played), "avg_moves": round(float(avg), 1) if avg is not None else None,
            "points": int(total),
        })
    return rows


@router.get("")
def leaderboard(limit: int = 50, db: Session = Depends(get_db)):
    return board_rows(db)[: max(1, min(limit, 200))]


@router.get("/me")
def my_rank(player: Player = Depends(current_player), db: Session = Depends(get_db)):
    return next((row for row in board_rows(db) if row["player_id"] == player.player_code), None)
