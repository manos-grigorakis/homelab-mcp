from contextlib import asynccontextmanager
from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse

from homelab_mcp.clients.prometheus_client import PrometheusClient
from homelab_mcp.services.metrics_service import MetricsService
from homelab_mcp.tools.server_tools import register_server_tools


@asynccontextmanager
async def app_lifespan(app):
    try:
        yield
    finally:
        await prometheus.close()


prometheus = PrometheusClient(base_url="https://prometheus.poolnode.net")
metrics_service = MetricsService(prometheus)

mcp = FastMCP("Homelab-MCP-Server", lifespan=app_lifespan)

register_server_tools(mcp, metrics_service)


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> PlainTextResponse:
    """MCP Server Health Check"""
    return PlainTextResponse("OK")


def main():
    mcp.run(transport="http", host="0.0.0.0", port=9000)


if __name__ == "__main__":
    main()
