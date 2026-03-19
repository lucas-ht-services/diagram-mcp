import logging
from typing import TYPE_CHECKING

from pydantic import BaseModel

from ..core.config import get_settings


if TYPE_CHECKING:
    from openai import OpenAI

    from ..models import IconEntry

logger = logging.getLogger("sync_icons")

_SYSTEM_PROMPT = """\
You generate search aliases for icons used in architecture diagrams.

Given an icon's slug, pack, and kind, return aliases \
that someone might type when searching for this icon. Include:
- Common abbreviations (e.g. "k8s" for kubernetes, "lb" for load balancer)
- Full expanded names (e.g. "elastic compute cloud" for ec2)
- Related concepts (e.g. "virtual machine" for ec2, "container" for docker)
- Well-known acronyms

Rules:
- Lowercase only
- No duplicates
- No alias that exactly matches the slug
- Keep each alias under 40 characters
- 3-8 aliases per icon
"""

_BATCH_SIZE = 40


class IconAliases(BaseModel):
    slug: str
    aliases: list[str]


class AliasResponse(BaseModel):
    icons: list[IconAliases]


def generate_aliases(entries: list[IconEntry], pack: str) -> dict[str, list[str]]:
    """
    Generate aliases for a list of icons using GPT 5.4 Nano.
    """
    settings = get_settings()

    if not settings.aliases:
        return {}

    if not settings.openai_api_key:
        logger.warning("[%s] OPENAI_API_KEY not set, skipping LLM alias generation", pack)
        return {}

    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
    result: dict[str, list[str]] = {}

    for i in range(0, len(entries), _BATCH_SIZE):
        batch = entries[i : i + _BATCH_SIZE]
        batch_result = _generate_batch(client, batch, pack)
        result.update(batch_result)

    logger.info("[%s] Generated LLM aliases for %d/%d icons", pack, len(result), len(entries))
    return result


def _generate_batch(
    client: OpenAI,
    entries: list[IconEntry],
    pack: str,
) -> dict[str, list[str]]:
    icons_desc = ", ".join(f"{e.slug} ({', '.join(e.kinds)})" for e in entries)
    user_prompt = f"Pack: {pack}\n\nGenerate aliases for these icons:\n{icons_desc}"

    try:
        response = client.responses.parse(
            model="gpt-5.4-nano",
            instructions=_SYSTEM_PROMPT,
            input=[{"role": "user", "content": user_prompt}],
            temperature=0.3,
            text_format=AliasResponse,
        )
        parsed: AliasResponse | None = response.output_parsed
        if parsed is None:
            logger.warning("[%s] LLM returned empty response, skipping batch", pack)
            return {}

        result: dict[str, list[str]] = {}
        for icon in parsed.icons:
            clean: list[str] = []
            seen: set[str] = set()

            for alias in icon.aliases:
                a = alias.lower().strip()
                if a and a != icon.slug and a not in seen and len(a) <= 40:
                    clean.append(a)
                    seen.add(a)

            result[icon.slug] = clean
        return result
    except Exception:
        logger.exception("[%s] LLM alias generation failed for batch", pack)
        return {}
