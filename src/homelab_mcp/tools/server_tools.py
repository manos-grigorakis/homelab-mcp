from fastmcp import FastMCP
from homelab_mcp.services.metrics_service import MetricsService


def register_server_tools(mcp: FastMCP, service: MetricsService):
    @mcp.tool(tags={"metrics", "server"})
    async def server_metrics_overview(node: str) -> dict:
        """Returns CPU/memory metrics overview for the given server node."""
        return await service.get_server_overview(node)
