import subprocess

from fastmcp.utilities.types import Image

from app.mcp import mcp


@mcp.tool()
def generate_diagram(title: str, d2_source: str, theme: int | None = None) -> Image:
    """
    Generate a diagram from D2 markup.

    D2 is a declarative diagram language. See https://d2lang.com for syntax.

    Args:
        title: Diagram title (used as the top-level label).
        d2_source: D2 source code defining the diagram. eg. `a -> b` for a simple directed edge from node "a" to node "b".
        theme: Optional D2 theme ID (0=default, 1=neutral grey, 3=grape, etc.).
    """
    source = f"title: {title}\n{d2_source}"

    cmd = ["d2", "-", "-"]
    if theme is not None:
        cmd.insert(1, f"--theme={theme}")

    result = subprocess.run(cmd, input=source, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        msg = f"D2 rendering failed: {result.stderr.strip()}"
        raise RuntimeError(msg)

    return Image(data=result.stdout.encode(), format="svg")
