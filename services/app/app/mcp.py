from fastmcp import FastMCP as FastMCPBase

from app.core.auth import get_auth_provider
from app.core.config import settings
from app.core.lifespan import fastmcp_lifespan


class FastMCP(FastMCPBase):
    def setup_tools(self) -> None:
        import app.tools.diagram.tools
        import app.tools.icons.tools  # noqa: F401


mcp = FastMCP(
    name="diagram-mcp",
    lifespan=fastmcp_lifespan,
    auth=get_auth_provider(settings.auth_token),
)

mcp.setup_tools()

mcp_app = mcp.http_app(
    path="/mcp",
    transport="streamable-http",
    stateless_http=True,
    json_response=True,
)
