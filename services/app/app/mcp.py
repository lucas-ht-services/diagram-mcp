from fastmcp import FastMCP as FastMCPBase

from app.core.lifespan import fastmcp_lifespan


class FastMCP(FastMCPBase):
    def setup_tools(self) -> None:
        import app.tools.diagram.tools
        import app.tools.icons.tools  # noqa: F401


mcp = FastMCP(
    name="diagram-mcp",
    lifespan=fastmcp_lifespan,
)

mcp.setup_tools()

mcp_app = mcp.http_app(
    path="/mcp",
    transport="streamable-http",
    stateless_http=True,
    json_response=True,
)
