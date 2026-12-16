"""IsardVDI MCP server over standard input and output."""

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .desktops import Desktop, desktops, find_desktop

mcp = FastMCP("isard-mcp")
READ_ONLY = ToolAnnotations(readOnlyHint=True)


@mcp.tool(annotations=READ_ONLY)
def isard_list() -> list[Desktop]:
    """List the current account's desktops with their IDs, names, states and IPs."""
    return desktops()


@mcp.tool(annotations=READ_ONLY)
def isard_status(desktop_id: str) -> Desktop:
    """Get the current state of a desktop by its exact ID from isard_list."""
    return find_desktop(desktop_id)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
