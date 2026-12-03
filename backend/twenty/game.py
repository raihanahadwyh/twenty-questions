from langgraph.checkpoint.memory import InMemorySaver

from twenty import rules
from twenty.graph import build_graph


def public_view(game_id: str, secret_id: str, values: dict):
    secret = rules.BY_ID[secret_id]
    status = values.get("status") or "active"
    used = values.get("used", 0)
    hinted = bool(values.get("hinted"))
    finished = status in ("won", "lost")
    message = None
    if status == "won":
        message = f"You got it in {used} moves."
    elif status == "lost":
        message = f"Out of questions. It was the {secret['name']}."
    return {
        "game_id": str(game_id),
        "category": secret["category"],
        "history": values.get("history", []),
        "used": used,
        "max": rules.MAX_QUESTIONS,
        "remaining": rules.MAX_QUESTIONS - used,
        "status": status,
        "hinted": hinted,
        "hint_ready": status == "active" and used >= rules.HINT_AFTER and not hinted,
        "score": rules.score(status, used),
        "answer": secret["name"] if finished else None,
        "message": message,
    }


class Store:
    def __init__(self, checkpointer=None):
        self.graph = build_graph(checkpointer or InMemorySaver())

    def config(self, game_id):
        return {"configurable": {"thread_id": str(game_id)}}

    def state(self, game_id):
        return self.graph.get_state(self.config(game_id)).values

    def check(self, game_id, turn: dict):
        values = self.state(game_id)
        if values.get("status") in ("won", "lost"):
            raise rules.BadMove("Game over. Start a new one.", "GAME_OVER")
        if turn["action"] == "hint":
            if values.get("hinted"):
                raise rules.BadMove("You have already used your hint.", "HINT_USED")
            if values.get("used", 0) < rules.HINT_AFTER:
                raise rules.BadMove(f"A hint unlocks after {rules.HINT_AFTER} moves.", "HINT_NOT_READY")

    def play(self, game_id, secret_id: str, turn: dict):
        if turn["action"] in ("ask", "guess"):
            turn = {**turn, "text": rules.clean_line(turn.get("text", ""))}
        self.check(game_id, turn)
        return self.graph.invoke({"turn": turn, "secret_id": secret_id}, self.config(game_id))

    def view(self, game_id, secret_id: str):
        return public_view(game_id, secret_id, self.state(game_id))
