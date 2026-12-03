import json
import re
import time
from functools import lru_cache

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, ValidationError

from twenty import practice
from twenty.meter import meter
from twenty.settings import is_fake, llm_settings


class BadReply(RuntimeError):
    pass


class LLMError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def get_llm():
    options = llm_settings()
    extra = {}
    if options["api_key"]:
        extra["api_key"] = options["api_key"]
    if options["base_url"]:
        extra["base_url"] = options["base_url"]
    return init_chat_model(
        options["model"],
        model_provider=options["provider"],
        timeout=30,
        max_retries=1,
        **extra,
    )


def ask(system: str, user: str):
    if is_fake():
        return practice.reply(system, user)
    started = time.perf_counter()
    try:
        response = get_llm().invoke([SystemMessage(content=system), HumanMessage(content=user)])
    except Exception as error:
        raise LLMError("The host could not be reached. Your move was not counted, try again.") from error
    usage = getattr(response, "usage_metadata", None) or {}
    meter.record(time.perf_counter() - started, usage.get("input_tokens", 0), usage.get("output_tokens", 0))
    text = response.text() if callable(response.text) else response.text
    return str(text).strip()


def ask_json(system: str, user: str, shape: type[BaseModel], tries: int = 2):
    rule = (
        "\nReply with only a JSON object with the fields: "
        + ", ".join(shape.model_fields)
        + ". Do not use Markdown code fences."
    )
    for _ in range(tries):
        found = re.search(r"\{.*\}", ask(system + rule, user), re.DOTALL)
        if not found:
            continue
        try:
            return shape.model_validate(json.loads(found.group(0)))
        except (json.JSONDecodeError, ValidationError):
            continue
    raise BadReply(f"No valid {shape.__name__} in the model's answers.")
