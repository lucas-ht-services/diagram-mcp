from typing import Annotated, Literal

from fastmcp import Context  # noqa: TC002 - required at runtime for FastMCP injection
from pydantic import Field

from app.core.icons import IconRegistry
from app.mcp import mcp


PACK_NAMES = Literal["aws", "azure", "cncf", "gcp", "k8s", "lucide", "simple_icons"]

ICON_KINDS = Literal[
    "ai-ml",
    "analytics",
    "blockchain",
    "brand",
    "business",
    "category",
    "cloud-resource",
    "cloud-service",
    "cncf-project",
    "compute",
    "containers",
    "cost-management",
    "customer-enablement",
    "database",
    "developer-tools",
    "end-user-computing",
    "frontend",
    "games",
    "group",
    "integration",
    "iot",
    "k8s-resource",
    "management",
    "media",
    "migration",
    "networking",
    "quantum",
    "satellite",
    "security",
    "storage",
    "ui",
]


@mcp.tool()
def search_icons(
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
    ctx: Context,
    pack: Annotated[
        PACK_NAMES | None,
        Field(
            default=None,
            description=("Restrict search to a single icon pack. Omit to search across all packs."),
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

    Fuzzy-matches the query against icon names, aliases, and kinds across all 7 icon packs
    (~7000 icons). Returns matching icons ranked by relevance with their full ID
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
        lines.append(f"  {icon.id} [{icon.kind}] - {aliases_str}")

    return "\n".join(lines)


@mcp.tool()
def list_icons(
    pack: Annotated[
        PACK_NAMES,
        Field(
            description="Icon pack to list icons from.",
            examples=["aws", "k8s", "lucide"],
        ),
    ],
    ctx: Context,
    kind: Annotated[
        ICON_KINDS | None,
        Field(
            default=None,
            description=(
                "Filter icons by category/kind within the selected pack. "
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
    lines.extend(f"  {icon.id} [{icon.kind}]" for icon in results)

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
