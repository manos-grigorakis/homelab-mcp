from homelab_mcp.clients.prometheus_client import PrometheusClient


class MetricsService:
    def __init__(self, prometheus: PrometheusClient):
        self.prometheus = prometheus

    async def get_server_overview(self, node: str) -> dict[str, object]:
        uptime_seconds = await self.prometheus.uptime(node)
        cpu_usage = await self.prometheus.cpu_usage(node)
        memory_usage = await self.prometheus.memory_usage(node)
        system_load = await self.prometheus.system_load(node)
        cpu_max_temp = await self.prometheus.cpu_max_temp(node)
        nvme_disks_temp = await self.prometheus.nvme_disk_temperatures(node)

        return {
            "node_name": node,
            "uptime_in_days": round(uptime_seconds / 86400, 1),  # seconds to days
            "cpu_usage_percent": round(cpu_usage, 2),
            "memory_usage_percent": round(memory_usage, 2),
            "system_load_percent": round(system_load, 2),
            "cpu_max_temp_celsius": int(cpu_max_temp),
            "nvme_disks_temp_celsius": {
                chip: round(temp, 1) for chip, temp in nvme_disks_temp.items()
            },
        }
