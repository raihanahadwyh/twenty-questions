import re

from fastapi.testclient import TestClient

from api.database import SessionLocal
from api.tables import Game
from sqlalchemy import select


def secret_of(game_id):
    with SessionLocal() as db:
        return db.scalar(select(Game.secret_id).where(Game.id == game_id))


def start(client):
    reply = client.post("/api/games")
    assert reply.status_code == 201
    return reply.json()


def test_register_login_logout_and_duplicates(client, make_player):
    own, me = make_player()
    assert me["player_id"].startswith("TQ-")
    assert own.get("/api/auth/me").json()["username"] == me["username"]
    dup = own.post("/api/auth/register", json={"email": me["email"], "username": "other_name", "password": "password123"})
    assert dup.status_code == 409 and dup.json()["code"] == "EMAIL_TAKEN"
    dup = own.post("/api/auth/register", json={"email": "new@example.com", "username": me["username"].upper(), "password": "password123"})
    assert dup.json()["code"] == "USERNAME_TAKEN"
    assert own.post("/api/auth/logout").status_code == 200
    assert own.get("/api/auth/me").status_code == 401
    bad = own.post("/api/auth/login", json={"email": me["email"], "password": "wrong-password"})
    assert bad.status_code == 401
    ok = own.post("/api/auth/login", json={"email": me["email"], "password": "password123"})
    assert ok.status_code == 200 and own.get("/api/auth/me").status_code == 200


def test_player_ids_are_unique(make_player):
    ids = {make_player()[1]["player_id"] for _ in range(4)}
    assert len(ids) == 4


def test_username_and_password_change(make_player):
    own, me = make_player()
    assert own.patch("/api/players/me", json={"username": "brand_new"}).json()["username"] == "brand_new"
    assert own.patch("/api/players/me", json={"player_id": "TQ-000999", "username": "brand_new"}).json()["player_id"] == me["player_id"]
    assert own.post("/api/auth/change-password", json={"current_password": "nope", "new_password": "another-pass1"}).status_code == 400
    assert own.post("/api/auth/change-password", json={"current_password": "password123", "new_password": "another-pass1"}).status_code == 200
    fresh = TestClient(own.app)
    assert fresh.post("/api/auth/login", json={"email": me["email"], "password": "another-pass1"}).status_code == 200


def test_forgot_and_reset_password(make_player, capsys):
    own, me = make_player()
    unknown = own.post("/api/auth/forgot-password", json={"email": "nobody@example.com"})
    known = own.post("/api/auth/forgot-password", json={"email": me["email"]})
    assert unknown.json() == known.json()
    token = re.search(r"token=(\S+)", capsys.readouterr().out).group(1)
    assert own.post("/api/auth/reset-password", json={"token": token, "password": "reset-pass-99"}).status_code == 200
    assert own.post("/api/auth/reset-password", json={"token": token, "password": "reset-pass-00"}).status_code == 400
    assert own.get("/api/auth/me").status_code == 401
    assert own.post("/api/auth/login", json={"email": me["email"], "password": "reset-pass-99"}).status_code == 200


def test_full_game_wins_and_hides_secret(make_player):
    own, me = make_player()
    game = start(own)
    gid = game["game_id"]
    assert game["answer"] is None and "secret" not in str(game).lower()
    secret = secret_of(gid)
    moved = own.post(f"/api/games/{gid}/ask", json={"text": "Is it big?"}).json()
    assert moved["used"] == 1 and moved["remaining"] == 19 and secret not in str(moved).lower()
    assert own.post(f"/api/games/{gid}/guess", json={"text": "definitely wrong"}).json()["used"] == 2
    won = own.post(f"/api/games/{gid}/guess", json={"text": secret}).json()
    assert won["status"] == "won" and won["answer"] == secret and won["score"] == 100 + 5 * 17
    assert own.post(f"/api/games/{gid}/ask", json={"text": "Still there?"}).status_code == 409
    assert own.get("/api/players/me/stats").json()["points"] == 185
    board = own.get("/api/leaderboard").json()
    mine = next(row for row in board if row["player_id"] == me["player_id"])
    assert mine["wins"] == 1 and "email" not in mine


def test_lost_game_hint_and_validation(make_player):
    own, _ = make_player()
    gid = start(own)["game_id"]
    assert own.post(f"/api/games/{gid}/hint").status_code == 409
    assert own.post(f"/api/games/{gid}/ask", json={"text": "x"}).status_code == 422
    assert own.post(f"/api/games/{gid}/ask", json={"text": "x" * 201}).status_code == 422
    for _ in range(10):
        own.post(f"/api/games/{gid}/ask", json={"text": "Is it alive?"})
    assert own.get(f"/api/games/{gid}").json()["hint_ready"] is True
    assert own.post(f"/api/games/{gid}/hint").status_code == 200
    assert own.post(f"/api/games/{gid}/hint").status_code == 409
    for _ in range(9):
        last = own.post(f"/api/games/{gid}/ask", json={"text": "Is it alive?"}).json()
    assert last["status"] == "lost" and last["answer"] and last["score"] == 0
    assert own.get("/api/players/me/stats").json()["losses"] == 1


def test_ownership_is_enforced(make_player):
    alice, _ = make_player()
    bob, _ = make_player()
    gid = start(alice)["game_id"]
    assert bob.get(f"/api/games/{gid}").status_code == 404
    assert bob.post(f"/api/games/{gid}/ask", json={"text": "Is it big?"}).status_code == 404
    assert TestClient(alice.app).get(f"/api/games/{gid}").status_code == 401


def test_abandoned_game_is_not_a_win(make_player):
    own, me = make_player()
    gid = start(own)["game_id"]
    assert own.post(f"/api/games/{gid}/abandon").json()["status"] == "abandoned"
    assert own.post(f"/api/games/{gid}/abandon").status_code == 409
    assert all(row["player_id"] != me["player_id"] for row in own.get("/api/leaderboard").json())
    assert own.get("/api/players/me/stats").json()["abandoned"] == 1


def test_game_survives_backend_restart(client, make_player):
    own, me = make_player()
    gid = start(own)["game_id"]
    own.post(f"/api/games/{gid}/ask", json={"text": "Is it big?"})
    cookie = own.cookies.get("tq_session")
    original = client.app.state.store
    with TestClient(client.app) as restarted:
        assert client.app.state.store is not original
        restarted.cookies.set("tq_session", cookie)
        view = restarted.get(f"/api/games/{gid}").json()
        assert view["used"] == 1 and len(view["history"]) == 2
        assert restarted.post(f"/api/games/{gid}/ask", json={"text": "Is it alive?"}).json()["used"] == 2
    client.app.state.store = original
