from typing import Annotated

from fastmcp import Context  # noqa: TC002
from fastmcp.utilities.types import Image
from pydantic import Field

from app.core.diagram import DiagramSpec, compile_spec, render_d2
from app.core.icons import IconRegistry
from app.mcp import mcp


@mcp.tool()
def generate_diagram(
    ctx: Context,
    spec: Annotated[
        DiagramSpec,
        Field(
            description=(
                "Diagram specification. Define nodes with shapes and icons, "
                "edges with labels and styles, and groups to organize nodes into containers. "
                "Use icon IDs from search_icons (e.g. 'aws/ec2') for node/group icons."
            ),
        ),
    ],
) -> Image:
    """
    Generate a diagram from a structured specification.

    Compiles the spec into D2 source and renders it.
    Use search_icons to find icon IDs, then reference them in node/group specs.
    Supports shapes, styled edges (solid/dashed/dotted/animated), groups, themes, and sketch mode.
    """
    registry: IconRegistry = ctx.lifespan_context["icon_registry"]

    def icon_resolver(icon_id: str) -> str | None:
        icon = registry.get(icon_id)
        return icon.path if icon else None

    source = compile_spec(spec, icon_resolver)
    output = render_d2(
        source,
        theme=spec.theme,
        sketch=spec.sketch,
        pad=spec.pad,
        output_format=spec.format.value,
    )

    return Image(data=output, format=spec.format.value)
