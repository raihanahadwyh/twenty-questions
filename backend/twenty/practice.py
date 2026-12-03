import json
import re

from twenty import rules


def reply(system: str, user: str):
    found = re.search(r"The secret is ([a-z]+)\.", system)
    secret_id = found.group(1) if found else "elephant"
    if "one-sentence hint" in system:
        return json.dumps({"hint": rules.fallback_hint(secret_id)})
    return json.dumps({"answer": rules.practice_answer(secret_id, user)})
