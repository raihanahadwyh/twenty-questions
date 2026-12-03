from datetime import timedelta

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.config import APP_ENV, COOKIE, FRONTEND_ORIGIN, RESET_MINUTES, SESSION_DAYS
from api.deps import current_player, current_session, get_db
from api.errors import ApiError
from api.schemas import ChangePasswordIn, ForgotIn, LoginIn, RegisterIn, ResetIn
from api.security import check_password, digest, hash_password, new_token
from api.tables import AuthSession, Player, ResetToken, User, now, player_seq

router = APIRouter(prefix="/auth")


def me(player: Player):
    return {
        "email": player.user.email,
        "username": player.username,
        "player_id": player.player_code,
        "joined": player.created_at.isoformat(),
    }


def open_session(db: Session, user: User, response: Response):
    token = new_token()
    db.add(AuthSession(user_id=user.id, token_hash=digest(token), expires_at=now() + timedelta(days=SESSION_DAYS)))
    db.commit()
    response.set_cookie(
        COOKIE, token, httponly=True, samesite="lax", secure=APP_ENV == "production",
        max_age=SESSION_DAYS * 86400, path="/",
    )


def username_taken(db: Session, username: str, ignore: Player | None = None):
    query = select(Player).where(func.lower(Player.username) == username.lower())
    found = db.scalar(query)
    return bool(found and (ignore is None or found.id != ignore.id))


@router.post("/register", status_code=201)
def register(body: RegisterIn, response: Response, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise ApiError(409, "That email is already registered.", "EMAIL_TAKEN")
    if username_taken(db, body.username):
        raise ApiError(409, "That username is taken.", "USERNAME_TAKEN")
    try:
        user = User(email=email, password_hash=hash_password(body.password))
        db.add(user)
        db.flush()
        number = db.scalar(select(player_seq.next_value()))
        player = Player(user_id=user.id, player_code=f"TQ-{number:06d}", username=body.username)
        db.add(player)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "That email or username is already taken.", "ACCOUNT_TAKEN")
    open_session(db, user, response)
    return me(player)


@router.post("/login")
def login(body: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.strip().lower()))
    if not user or not check_password(user.password_hash, body.password):
        raise ApiError(401, "Invalid email or password.", "INVALID_CREDENTIALS")
    player = db.scalar(select(Player).where(Player.user_id == user.id))
    open_session(db, user, response)
    return me(player)


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    token = request.cookies.get(COOKIE)
    if token:
        db.execute(delete(AuthSession).where(AuthSession.token_hash == digest(token)))
        db.commit()
    response.delete_cookie(COOKIE, path="/")
    return {"message": "Logged out."}


@router.get("/me")
def whoami(player: Player = Depends(current_player)):
    return me(player)


@router.post("/forgot-password")
def forgot(body: ForgotIn, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user:
        token = new_token()
        db.add(ResetToken(user_id=user.id, token_hash=digest(token), expires_at=now() + timedelta(minutes=RESET_MINUTES)))
        db.commit()
        print(f"\n=== PASSWORD RESET for {email} (valid {RESET_MINUTES} min) ===\n"
              f"{FRONTEND_ORIGIN}/reset-password?token={token}\n", flush=True)
    return {"message": "If an account exists for that email, a reset link has been sent. "
                       "In this local demo, the link is printed in the backend console."}


@router.post("/reset-password")
def reset(body: ResetIn, db: Session = Depends(get_db)):
    row = db.scalar(select(ResetToken).where(
        ResetToken.token_hash == digest(body.token), ResetToken.used_at.is_(None), ResetToken.expires_at > now()))
    if not row:
        raise ApiError(400, "This reset link is invalid or has expired.", "INVALID_TOKEN")
    user = db.get(User, row.user_id)
    user.password_hash = hash_password(body.password)
    row.used_at = now()
    db.execute(delete(AuthSession).where(AuthSession.user_id == user.id))
    db.commit()
    return {"message": "Password updated. You can log in now."}


@router.post("/change-password")
def change_password(
    body: ChangePasswordIn,
    player: Player = Depends(current_player),
    session: AuthSession = Depends(current_session),
    db: Session = Depends(get_db),
):
    if not check_password(player.user.password_hash, body.current_password):
        raise ApiError(400, "Current password is incorrect.", "WRONG_PASSWORD")
    user = db.get(User, player.user_id)
    user.password_hash = hash_password(body.new_password)
    db.execute(delete(AuthSession).where(AuthSession.user_id == user.id, AuthSession.id != session.id))
    db.commit()
    return {"message": "Password changed. Other devices were logged out."}
