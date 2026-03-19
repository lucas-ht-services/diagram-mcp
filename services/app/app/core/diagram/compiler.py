from typing import TYPE_CHECKING

from app.core.diagram.constants import EDGE_STYLE_TO_D2, NODE_SHAPE_TO_D2
from app.core.diagram.models import (
    DiagramSpec,
    EdgeSpec,
    GroupSpec,
    NodeSpec,
    StyleSpec,
)


if TYPE_CHECKING:
    from collections.abc import Callable


def compile_spec(spec: DiagramSpec, icon_resolver: Callable[[str], str | None]) -> str:
    """
    Compile a DiagramSpec into D2 source code.
    """
    lines: list[str] = []

    if spec.title:
        lines.append(f"title: |md {spec.title} |")

    if spec.direction:
        lines.append(f"direction: {spec.direction.value}")

    if lines:
        lines.append("")

    grouped_node_ids: set[str] = set()
    for group in spec.groups:
        grouped_node_ids.update(group.children)

    nodes_by_id: dict[str, NodeSpec] = {node.id: node for node in spec.nodes}

    lines.extend(
        _compile_node(node, icon_resolver) for node in spec.nodes if node.id not in grouped_node_ids
    )
    lines.extend(_compile_group(group, nodes_by_id, icon_resolver) for group in spec.groups)

    if spec.edges:
        lines.append("")
        lines.extend(_compile_edge(edge) for edge in spec.edges)

    return "\n".join(lines) + "\n"


def _compile_node(node: NodeSpec, icon_resolver: Callable[[str], str | None]) -> str:
    props: list[str] = []

    if node.shape:
        d2_shape = NODE_SHAPE_TO_D2.get(node.shape.value, node.shape.value)
        props.append(f"shape: {d2_shape}")

    if node.icon:
        resolved = icon_resolver(node.icon)
        if resolved:
            props.append(f"icon: {resolved}")

    if node.tooltip:
        props.append(f"tooltip: {_quote(node.tooltip)}")

    if node.link:
        props.append(f"link: {_quote(node.link)}")

    if node.style:
        props.extend(_compile_style(node.style))

    label = _quote(node.label)

    if not props:
        return f"{node.id}: {label}"

    inner = "\n".join(f"  {p}" for p in props)
    return f"{node.id}: {label} {{\n{inner}\n}}"


def _compile_edge(edge: EdgeSpec) -> str:
    arrow = edge.direction.value if edge.direction else "->"

    base = f"{edge.from_id} {arrow} {edge.to_id}"

    if edge.label:
        base += f": {_quote(edge.label)}"

    props: list[str] = []
    if edge.style and edge.style != "animated":
        dash = EDGE_STYLE_TO_D2.get(edge.style.value)
        if dash is not None and dash > 0:
            props.append(f"style.stroke-dash: {dash}")
    if edge.style and edge.style == "animated":
        props.append("style.animated: true")

    if not props:
        return base

    inner = "\n".join(f"  {p}" for p in props)
    return f"{base} {{\n{inner}\n}}"


def _compile_group(
    group: GroupSpec,
    nodes_by_id: dict[str, NodeSpec],
    icon_resolver: Callable[[str], str | None],
) -> str:
    lines: list[str] = [f"{group.id}: {_quote(group.label)} {{"]

    if group.icon:
        resolved = icon_resolver(group.icon)
        if resolved:
            lines.append(f"  icon: {resolved}")

    if group.style:
        lines.extend(f"  {prop}" for prop in _compile_style(group.style))

    for child_id in group.children:
        node = nodes_by_id.get(child_id)
        if node:
            child_lines = _compile_node(node, icon_resolver)
            lines.extend(f"  {line}" for line in child_lines.split("\n"))
        else:
            lines.append(f"  {child_id}")

    lines.append("}")
    return "\n".join(lines)


def _compile_style(style: StyleSpec) -> list[str]:
    props: list[str] = []

    if style.fill is not None:
        props.append(f'style.fill: "{style.fill}"')
    if style.stroke is not None:
        props.append(f'style.stroke: "{style.stroke}"')
    if style.font_color is not None:
        props.append(f'style.font-color: "{style.font_color}"')
    if style.border_radius is not None:
        props.append(f"style.border-radius: {style.border_radius}")
    if style.opacity is not None:
        props.append(f"style.opacity: {style.opacity}")
    if style.shadow is not None:
        props.append(f"style.shadow: {str(style.shadow).lower()}")
    if style.bold is not None:
        props.append(f"style.bold: {str(style.bold).lower()}")
    if style.italic is not None:
        props.append(f"style.italic: {str(style.italic).lower()}")

    return props


def _quote(text: str) -> str:
    if any(c in text for c in ('"', "'", "{", "}", ":", ";", "\n")):
        return f"|{text}|"
    return text
