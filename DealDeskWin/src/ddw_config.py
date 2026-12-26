from typing import TypeVar

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

load_dotenv()

MODEL = "claude-haiku-5-5"   # switch to claude-sonnet-5-5 for better research
T = TypeVar("T", bound=BaseModel)


class StructuredOutputError(Exception):
    pass


def get_client() -> Anthropic:
    return Anthropic(max_retries=0, timeout=120)


def strip_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def ask_structured(system: str, user_text: str, schema: type[T], max_tokens: int = 2000) -> T:
    client = get_client()
    messages = [{"role": "user", "content": user_text}]
    for attempt in range(2):
        msg = client.messages.create(model=MODEL, max_tokens=max_tokens,
                                     system=system, messages=messages)
        text = "".join(b.text for b in msg.content if b.type == "text")
        try:
            return schema.model_validate_json(strip_fences(text))
        except ValidationError as e:
            if attempt == 1:
                raise StructuredOutputError(f"Invalid JSON after retry: {e}") from e
            messages += [{"role": "assistant", "content": text},
                         {"role": "user", "content": f"Invalid. Errors:\n{e}\nReply with ONLY corrected JSON."}]
    raise AssertionError("unreachable")