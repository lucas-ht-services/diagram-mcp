import logging
from typing import TYPE_CHECKING

from pydantic import BaseModel

from ..core.config import get_settings, load_icon_kinds


if TYPE_CHECKING:
    from openai import OpenAI

    from ..models import IconEntry

logger = logging.getLogger("sync_icons")

_BATCH_SIZE = 40


def _build_system_prompt() -> str:
    kinds = load_icon_kinds()
    kinds_list = "\n".join(f"- {k['name']}: {k['description']}" for k in kinds)
    return f"""\
You classify icons used in architecture diagrams into categories.

Given an icon's slug and pack, assign 1-3 kinds from the allowed list below.
Pick the most specific kinds that apply. Every icon must have at least one kind.

Allowed kinds:
{kinds_list}

Rules:
- Only use kinds from the list above
- Assign 1-3 kinds per icon, ordered by relevance (most relevant first)
- Consider the icon's name, the pack it belongs to, and its likely usage in diagrams
"""


class IconKinds(BaseModel):
    slug: str
    kinds: list[str]


class KindsResponse(BaseModel):
    icons: list[IconKinds]


def generate_kinds(entries: list[IconEntry], pack: str) -> dict[str, list[str]]:
    """
    Generate kinds for a list of icons using GPT 5.4 Nano.
    """
    settings = get_settings()

    if not settings.kinds:
        return {}

    if not settings.openai_api_key:
        logger.warning("[%s] OPENAI_API_KEY not set, skipping LLM kind generation", pack)
        return {}

    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
    result: dict[str, list[str]] = {}

    for i in range(0, len(entries), _BATCH_SIZE):
        batch = entries[i : i + _BATCH_SIZE]
        batch_result = _generate_batch(client, batch, pack)
        result.update(batch_result)

    logger.info("[%s] Generated LLM kinds for %d/%d icons", pack, len(result), len(entries))
    return result


def _generate_batch(
    client: OpenAI,
    entries: list[IconEntry],
    pack: str,
) -> dict[str, list[str]]:
    allowed = {k["name"] for k in load_icon_kinds()}
    icons_desc = ", ".join(e.slug for e in entries)
    user_prompt = f"Pack: {pack}\n\nClassify these icons:\n{icons_desc}"

    try:
        response = client.responses.parse(
            model="gpt-5.4-nano",
            instructions=_build_system_prompt(),
            input=[{"role": "user", "content": user_prompt}],
            temperature=0.3,
            text_format=KindsResponse,
        )
        parsed: KindsResponse | None = response.output_parsed
        if parsed is None:
            logger.warning("[%s] LLM returned empty response, skipping batch", pack)
            return {}

        result: dict[str, list[str]] = {}
        for icon in parsed.icons:
            clean = [k for k in icon.kinds if k in allowed]
            if clean:
                result[icon.slug] = clean
        return result
    except Exception:
        logger.exception("[%s] LLM kind generation failed for batch", pack)
        return {}
