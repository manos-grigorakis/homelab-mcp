from fastmcp import FastMCP
from homelab_mcp.services.metrics_service import MetricsService


def register_server_tools(mcp: FastMCP, service: MetricsService):
    @mcp.tool(tags={"metrics", "server"})
    async def server_metrics_overview(node: str) -> dict:
        """
        Returns the current health and real-time metrics of the server.
        Use this tool when the user asks about the current state.
        """
        return await service.get_server_overview(node)

    @mcp.tool(tags={"metrics", "server"})
    async def server_metrics_over_time(node: str, days: int) -> dict:
        """
        Returns historical statistics (minimum, average and maximum values) over a specified period.
        This tool does not return the current state.
        """
        return await service.get_server_metrics_over_time(node, days)
