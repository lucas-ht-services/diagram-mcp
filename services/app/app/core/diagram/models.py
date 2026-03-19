from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class NodeShape(StrEnum):
    RECTANGLE = "rectangle"
    SQUARE = "square"
    PAGE = "page"
    PARALLELOGRAM = "parallelogram"
    DOCUMENT = "document"
    CYLINDER = "cylinder"
    QUEUE = "queue"
    PACKAGE = "package"
    STEP = "step"
    CALLOUT = "callout"
    STORED_DATA = "stored_data"
    PERSON = "person"
    DIAMOND = "diamond"
    OVAL = "oval"
    CIRCLE = "circle"
    HEXAGON = "hexagon"
    CLOUD = "cloud"
    TEXT = "text"
    CODE = "code"
    CLASS = "class"
    SQL_TABLE = "sql_table"


class EdgeStyle(StrEnum):
    SOLID = "solid"
    DASHED = "dashed"
    DOTTED = "dotted"
    ANIMATED = "animated"


class EdgeDirection(StrEnum):
    FORWARD = "->"
    BACKWARD = "<-"
    BIDIRECTIONAL = "<->"


class Direction(StrEnum):
    RIGHT = "right"
    DOWN = "down"
    LEFT = "left"
    UP = "up"


class OutputFormat(StrEnum):
    SVG = "svg"
    PNG = "png"
    GIF = "gif"


class StyleSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fill: str | None = Field(default=None, description="Background color as hex (e.g. '#e3f2fd').")
    stroke: str | None = Field(default=None, description="Border/stroke color as hex.")
    font_color: str | None = Field(default=None, description="Text color as hex.")
    border_radius: int | None = Field(default=None, description="Corner radius in pixels.")
    opacity: float | None = Field(
        default=None, ge=0.0, le=1.0, description="Opacity from 0.0 to 1.0."
    )
    shadow: bool | None = Field(default=None, description="Enable drop shadow.")
    bold: bool | None = Field(default=None, description="Bold text.")
    italic: bool | None = Field(default=None, description="Italic text.")


class NodeSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(description="Unique node identifier within the diagram.")
    label: str = Field(description="Display label for the node.")
    shape: NodeShape | None = Field(default=None, description="D2 shape type.")
    icon: str | None = Field(
        default=None,
        description="Icon ID from the icon registry (e.g. 'aws/ec2'). Use search_icons to find available icons.",
    )
    style: StyleSpec | None = Field(default=None, description="Visual style overrides.")
    tooltip: str | None = Field(default=None, description="Hover tooltip text.")
    link: str | None = Field(default=None, description="Clickable URL link.")


class EdgeSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_id: str = Field(description="Source node or group ID.")
    to_id: str = Field(description="Target node or group ID.")
    label: str | None = Field(default=None, description="Edge label text.")
    style: EdgeStyle | None = Field(
        default=None, description="Line style: solid, dashed, dotted, or animated."
    )
    direction: EdgeDirection | None = Field(
        default=None, description="Arrow direction: ->, <-, or <->."
    )


class GroupSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(description="Unique group identifier.")
    label: str = Field(description="Display label for the group container.")
    icon: str | None = Field(default=None, description="Icon ID for the group.")
    style: StyleSpec | None = Field(
        default=None, description="Visual style overrides for the container."
    )
    children: list[str] = Field(
        default_factory=list, description="IDs of nodes or groups contained in this group."
    )


class DiagramSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, description="Diagram title displayed at the top.")
    direction: Direction | None = Field(
        default=None, description="Layout direction: right, down, left, or up."
    )
    nodes: list[NodeSpec] = Field(description="Nodes in the diagram.")
    edges: list[EdgeSpec] = Field(
        default_factory=list, description="Connections between nodes/groups."
    )
    groups: list[GroupSpec] = Field(
        default_factory=list, description="Container groups for organizing nodes."
    )
    theme: int | None = Field(
        default=None,
        ge=0,
        le=303,
        description="D2 theme ID (0=default, 1=neutral grey, 200=dark mauve, etc.).",
    )
    sketch: bool = Field(default=False, description="Render in hand-drawn sketch style.")
    pad: int | None = Field(default=None, ge=0, description="Padding in pixels around the diagram.")
    format: OutputFormat = Field(
        default=OutputFormat.SVG, description="Output format: svg, png, or gif."
    )
