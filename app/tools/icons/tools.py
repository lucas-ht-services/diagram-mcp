from enum import StrEnum
from typing import Annotated

from fastmcp import Context  # noqa: TC002 - required at runtime for FastMCP injection
from pydantic import Field

from app.core.config import load_icon_kinds, load_sources
from app.core.icons import IconRegistry
from app.mcp import mcp


# fmt: off
# Dynamically create enums for icon packs and kinds based on the loaded registry data.
# The syntax is kinda clunky but it ensures the enums are always up-to-date with the actual data without manual maintenance.

PackName = StrEnum(
    "PackName",
    {
        name.upper().replace("-", "_"): name for name in sorted(load_sources().keys())
    }
)
IconKind = StrEnum(
    "IconKind",
    {
        kind["name"].upper().replace("-", "_"): kind["name"] for kind in load_icon_kinds()
    }
)
# fmt: on


@mcp.tool()
def search_icons(
    ctx: Context,
    query: Annotated[
        str,
        Field(
            description=(
                "Search term to fuzzy-match against icon names, aliases, and categories. "
                "Supports partial matches and typo tolerance."
            ),
            examples=["database", "ec2", "load balancer", "kubernetes", "github"],
        ),
    ],
    pack: Annotated[
        PackName | None,  # type: ignore
        Field(
            default=None,
            description="Restrict search to a single icon pack. Omit to search across all packs.",
        ),
    ] = None,
    limit: Annotated[
        int,
        Field(
            default=25,
            ge=1,
            le=100,
            description="Maximum number of results to return.",
        ),
    ] = 25,
) -> str:
    """
    Search for icons by name, alias, or category.

    Fuzzy-matches the query against icon names, aliases, and kinds across all icon packs.
    Returns matching icons ranked by relevance with their full ID
    (e.g. "aws/ec2") that can be used directly in diagrams.
    """
    limit = min(max(limit, 1), 100)
    registry: IconRegistry = ctx.lifespan_context["icon_registry"]
    results = registry.search(query, pack=pack, limit=limit)

    if not results:
        return f'No icons found matching "{query}".'

    lines = [f'Found {len(results)} icon(s) matching "{query}":\n']
    for icon in results:
        aliases_str = ", ".join(icon.aliases[:5])
        kinds_str = ", ".join(icon.kinds)
        lines.append(f"  {icon.id} [{kinds_str}] - {aliases_str}")

    return "\n".join(lines)


@mcp.tool()
def list_icons(
    ctx: Context,
    pack: Annotated[
        PackName,  # type: ignore
        Field(
            description="Icon pack to list icons from.",
            examples=["aws", "k8s", "lucide"],
        ),
    ],
    kind: Annotated[
        IconKind | None,  # type: ignore
        Field(
            default=None,
            description=(
                "Filter icons that have this kind. Icons can have multiple kinds. "
                "Omit to list all icons in the pack."
            ),
        ),
    ] = None,
) -> str:
    """
    List all icons in a specific icon pack, optionally filtered by kind.

    Use this to browse available icons when you know which pack to look in.
    Use search_icons instead when you need to find icons by keyword across all packs.
    """
    registry: IconRegistry = ctx.lifespan_context["icon_registry"]
    results = registry.list_icons(pack=pack, kind=kind)

    if not results:
        filter_desc = f' with kind "{kind}"' if kind else ""
        return f'No icons found in pack "{pack}"{filter_desc}.'

    lines = [f'{len(results)} icon(s) in "{pack}"' + (f" [{kind}]" if kind else "") + ":\n"]
    lines.extend(f"  {icon.id} [{', '.join(icon.kinds)}]" for icon in results)

    return "\n".join(lines)


@mcp.tool()
def list_icon_packs(ctx: Context) -> str:
    """
    List all available icon packs with their metadata (name, icon count).

    Call this first to discover which packs are available before using
    search_icons or list_icons.
    """
    registry: IconRegistry = ctx.lifespan_context["icon_registry"]
    packs = registry.list_packs()

    lines = [f"{len(packs)} icon pack(s) available:\n"]
    lines.extend(f"  {p.name} — {p.icon_count} icons" for p in packs)

    return "\n".join(lines)
