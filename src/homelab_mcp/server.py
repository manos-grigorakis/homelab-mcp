from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse

mcp = FastMCP("Homelab-MCP-Server")


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> PlainTextResponse:
    """MCP Server Health Check"""
    return PlainTextResponse("OK")


def main():
    mcp.run(transport="http", host="0.0.0.0", port=9000)


if __name__ == "__main__":
    main()
