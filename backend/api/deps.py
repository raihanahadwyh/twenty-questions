from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config import COOKIE
from api.database import SessionLocal
from api.errors import ApiError
from api.security import digest
from api.tables import AuthSession, Player, now


def get_db():
    with SessionLocal() as db:
        yield db


def get_store(request: Request):
    return request.app.state.store


def current_session(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get(COOKIE)
    row = None
    if token:
        row = db.scalar(select(AuthSession).where(AuthSession.token_hash == digest(token), AuthSession.expires_at > now()))
    if not row:
        raise ApiError(401, "Please log in to continue.", "NOT_AUTHENTICATED")
    return row


def current_player(session: AuthSession = Depends(current_session), db: Session = Depends(get_db)):
    player = db.scalar(select(Player).where(Player.user_id == session.user_id))
    if not player:
        raise ApiError(401, "Please log in to continue.", "NOT_AUTHENTICATED")
    return player
