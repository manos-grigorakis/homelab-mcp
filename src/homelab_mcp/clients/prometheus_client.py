import httpx


class PrometheusClient:

    def __init__(self, base_url: str):
        self._client = httpx.AsyncClient(base_url=base_url)

    async def uptime(self, node: str):
        """Uptime of the provided node in seconds."""
        return await self._query(f'time() - node_boot_time_seconds{{node="{node}"}}')

    async def cpu_usage(self, node: str):
        """CPU usage of the provided node in percentage."""
        return await self._query(
            f'100 - (avg(rate(node_cpu_seconds_total{{node="{node}", mode="idle"}}[5m])) * 100)'
        )

    async def memory_usage(self, node: str):
        """Memory usage of the provided node in percentage."""
        return await self._query(
            f'(1 - (node_memory_MemAvailable_bytes{{node="{node}"}} / node_memory_MemTotal_bytes{{node="{node}"}})) * 100'
        )

    async def system_load(self, node: str):
        """System load of the provided node by CPU in percentage."""
        return await self._query(
            f'scalar(node_load1{{node="{node}"}}) * 100 / count(count(node_cpu_seconds_total{{node="{node}"}}) by (cpu))'
        )

    async def cpu_max_temp(self, node: str):
        """Max CPU temperature of the provided node."""
        return await self._query(
            f'max(node_hwmon_temp_celsius{{node="{node}", chip="platform_coretemp_0"}})'
        )

    async def nvme_disk_temperatures(self, node: str) -> dict[str, float]:
        """Temperature of NVMes disks of the provided node."""
        result = await self._query_vector(
            f'node_hwmon_temp_celsius{{node="{node}", chip=~"nvme_.*"}}'
        )

        if not result:
            raise ValueError(f"No disk temperature data returned for node {node}")

        return {r["metric"]["chip"]: float(r["value"][1]) for r in result}

    async def _query(self, promql: str) -> float:
        """For queries expecting one result."""
        result = await self._raw_query(promql)

        if not result:
            raise ValueError(f"No data returned for query: {promql}")

        return float(result[0]["value"][1])

    async def _query_vector(self, promql: str) -> list[dict]:
        """For queries expecting multiple series of result."""
        return await self._raw_query(promql)

    async def _raw_query(self, promql: str) -> list[dict]:
        response = await self._client.get("/api/v1/query", params={"query": promql})
        response.raise_for_status()
        data = response.json()
        return data["data"]["result"]

    async def close(self):
        await self._client.aclose()
