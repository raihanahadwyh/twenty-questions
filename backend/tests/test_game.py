import uuid

import pytest

from twenty import graph, rules
from twenty.game import Store
from twenty.llm import BadReply
from twenty.models import Hint


def new():
    return Store(), uuid.uuid4()


def ask(store, gid, secret="elephant", text="Does it have a trunk?"):
    return store.play(gid, secret, {"action": "ask", "text": text})


def test_guess_aliases_and_plurals():
    assert rules.is_correct("elephant", "an Elephant!")
    assert rules.is_correct("bicycle", "the bike")
    assert rules.is_correct("pizza", "pizzas")
    assert not rules.is_correct("elephant", "elephant seal")


def test_practice_host_answers_trunk_question_yes():
    store, gid = new()
    assert ask(store, gid)["history"][-1] == {"who": "host", "text": "yes"}


def test_host_only_says_allowed_words():
    store, gid = new()
    for text in ["Is it blue?", "Can it fly?", "Does it have a trunk?"]:
        assert ask(store, gid, text=text)["history"][-1]["text"] in ("yes", "no", "sometimes", "unclear")


def test_wrong_guess_costs_a_move_and_right_guess_wins():
    store, gid = new()
    values = store.play(gid, "moon", {"action": "guess", "text": "sun"})
    assert values["used"] == 1 and values.get("status") is None
    values = store.play(gid, "moon", {"action": "guess", "text": "the moon"})
    assert values["used"] == 2 and values["status"] == "won"


def test_twentieth_move_loses_and_blocks_more():
    store, gid = new()
    for _ in range(20):
        values = ask(store, gid)
    assert values["status"] == "lost" and values["used"] == 20
    assert "elephant" in values["history"][-1]["text"]
    with pytest.raises(rules.BadMove):
        ask(store, gid)


def test_hint_rules():
    store, gid = new()
    with pytest.raises(rules.BadMove):
        store.play(gid, "elephant", {"action": "hint"})
    for _ in range(10):
        ask(store, gid)
    values = store.play(gid, "elephant", {"action": "hint"})
    assert values["hinted"] and values["used"] == 11
    with pytest.raises(rules.BadMove):
        store.play(gid, "elephant", {"action": "hint"})


def test_hint_naming_the_secret_is_replaced(monkeypatch):
    store, gid = new()
    for _ in range(10):
        ask(store, gid)
    monkeypatch.setattr(graph, "ask_json", lambda *a, **k: Hint(hint="It is an elephant"))
    values = store.play(gid, "elephant", {"action": "hint"})
    assert "elephant" not in values["history"][-1]["text"].lower()


def test_failing_model_gives_unclear(monkeypatch):
    def broken(*args, **kwargs):
        raise BadReply("nope")
    monkeypatch.setattr(graph, "ask_json", broken)
    store, gid = new()
    assert ask(store, gid)["history"][-1]["text"] == "unclear"


@pytest.mark.parametrize("text", ["a", "x" * 201])
def test_bad_length_refused(text):
    store, gid = new()
    with pytest.raises(rules.BadMove):
        ask(store, gid, text=text)


def test_view_hides_secret_while_active():
    store, gid = new()
    ask(store, gid)
    view = store.view(gid, "elephant")
    assert view["answer"] is None and "elephant" not in str(view).lower()
