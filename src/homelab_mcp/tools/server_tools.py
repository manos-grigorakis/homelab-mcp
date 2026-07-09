from fastmcp import FastMCP
from homelab_mcp.services.metrics_service import MetricsService


def register_server_tools(mcp: FastMCP, service: MetricsService):
    @mcp.tool(tags={"metrics", "server"})
    async def server_metrics_overview(node: str) -> dict:
        """Returns system metrics overview for the given server node."""
        return await service.get_server_overview(node)

    @mcp.tool(tags={"metrics", "server"})
    async def server_temp_metrics_over_time(node: str, days: int) -> dict:
        """Returns temperature for hardware components for the given server node, over a specific period in days."""
        return await service.get_server_temp_metrics_over_time(node, days)
