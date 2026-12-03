from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import errors
from api.config import FRONTEND_ORIGIN
from api.database import Base, engine, ensure_database, make_checkpointer
from api.routers import auth, games, leaderboard, players
from twenty import rules
from twenty.game import Store
from twenty.settings import llm_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_database()
    Base.metadata.create_all(engine)
    saver, pool = make_checkpointer()
    app.state.store = Store(saver)
    options = llm_settings()
    print(f"Host model: {options['provider']}/{options['model']}", flush=True)
    yield
    pool.close()


app = FastAPI(title="Twenty Questions API", lifespan=lifespan)
errors.install(app)
app.add_middleware(CORSMiddleware, allow_origins=[FRONTEND_ORIGIN], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

for module in (auth, players, games, leaderboard):
    app.include_router(module.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/game/rules")
def game_rules():
    return {
        "max_questions": rules.MAX_QUESTIONS,
        "hint_after": rules.HINT_AFTER,
        "max_line": rules.MAX_LINE,
        "win_points": rules.WIN_POINTS,
        "bonus_per_unused": rules.BONUS_PER_LEFT,
        "categories": sorted({item["category"] for item in rules.SECRETS}),
    }
