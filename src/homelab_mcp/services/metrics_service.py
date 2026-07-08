from homelab_mcp.clients.prometheus_client import PrometheusClient


class MetricsService:
    def __init__(self, prometheus: PrometheusClient):
        self.prometheus = prometheus

    async def get_server_overview(self, node: str) -> dict:
        cpu_usage = await self.prometheus.cpu_usage(node)
        memory_usage = await self.prometheus.memory_usage(node)

        return {
            "cpu_usage_percent": round(cpu_usage, 2),
            "memory_usage_percent": round(memory_usage, 2),
        }
