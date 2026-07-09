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

    async def get_server_temp_metrics_over_time(
        self, node: str, days: int
    ) -> dict[str, object]:
        # CPU usage
        min_cpu_usage_over_time = await self.prometheus.min_cpu_usage_over_time(
            node, days
        )
        avg_cpu_usage_over_time = await self.prometheus.avg_cpu_usage_over_time(
            node, days
        )
        max_cpu_usage_over_time = await self.prometheus.max_cpu_usage_over_time(
            node, days
        )

        # Memory Usage
        min_memory_usage_over_time = await self.prometheus.min_memory_usage_over_time(
            node, days
        )
        avg_memory_usage_over_time = await self.prometheus.avg_memory_usage_over_time(
            node, days
        )
        max_memory_usage_over_time = await self.prometheus.max_memory_usage_over_time(
            node, days
        )

        # CPU temps
        min_cpu_temp_over_time = await self.prometheus.min_cpu_temp_over_time(
            node, days
        )
        avg_cpu_temp_over_time = await self.prometheus.avg_cpu_temp_over_time(
            node, days
        )
        max_cpu_temp_over_time = await self.prometheus.max_cpu_temp_over_time(
            node, days
        )

        # NVMe temps
        min_nvme_disks_temp = await self.prometheus.min_nvme_temp_over_time(node, days)
        avg_nvme_disks_temp = await self.prometheus.avg_nvme_temp_over_time(node, days)
        max_nvme_disks_temp = await self.prometheus.max_nvme_temp_over_time(node, days)

        temps = {}

        for chip in avg_nvme_disks_temp:
            temps[chip] = {
                "min": round(min_nvme_disks_temp[chip], 2),
                "avg": round(avg_nvme_disks_temp[chip], 2),
                "max": round(max_nvme_disks_temp[chip], 2),
            }

        return {
            "node_name": node,
            "period_days": days,
            "cpu_usage_percent": {
                "min": round(min_cpu_usage_over_time, 2),
                "avg": round(avg_cpu_usage_over_time, 2),
                "max": round(max_cpu_usage_over_time, 2),
            },
            "memory_usage_percent": {
                "min": round(min_memory_usage_over_time, 2),
                "avg": round(avg_memory_usage_over_time, 2),
                "max": round(max_memory_usage_over_time, 2),
            },
            "cpu_temp_celsius": {
                "min": round(min_cpu_temp_over_time, 2),
                "avg": round(avg_cpu_temp_over_time, 2),
                "max": round(max_cpu_temp_over_time, 2),
            },
            "nvmes_temp_celsius": temps,
        }
