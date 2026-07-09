import httpx

from typing import Literal

Aggregation = Literal["min", "avg", "max"]


class PrometheusClient:

    def __init__(self, base_url: str):
        self._client = httpx.AsyncClient(base_url=base_url)

    async def uptime(self, node: str) -> float:
        """Uptime of the provided node in seconds."""
        return await self._query(f'time() - node_boot_time_seconds{{node="{node}"}}')

    async def cpu_usage(self, node: str) -> float:
        """CPU usage of the provided node in percentage."""
        return await self._query(self._cpu_usage_query(node))

    async def memory_usage(self, node: str) -> float:
        """Memory usage of the provided node in percentage."""
        return await self._query(self._memory_usage_query(node))

    async def system_load(self, node: str) -> float:
        """System load of the provided node by CPU in percentage."""
        return await self._query(
            f'scalar(node_load1{{node="{node}"}}) * 100 / count(count(node_cpu_seconds_total{{node="{node}"}}) by (cpu))'
        )

    async def cpu_max_temp(self, node: str) -> float:
        """Max CPU temperature of the provided node."""
        return await self._query(f"max({self._cpu_max_temp_query(node)})")

    async def nvme_disk_temperatures(self, node: str) -> dict[str, float]:
        """Temperature of NVMes disks of the provided node."""
        result = await self._query_vector(
            f'node_hwmon_temp_celsius{{node="{node}", chip=~"nvme_.*"}}'
        )

        return {r["metric"]["chip"]: float(r["value"][1]) for r in result}

    async def avg_nvme_temp_over_time(self, node: str, days: int) -> dict[str, float]:
        result = await self._nvme_temp_over_time("avg", node, days)

        return {r["metric"]["chip"]: float(r["value"][1]) for r in result}

    async def min_nvme_temp_over_time(self, node: str, days: int) -> dict[str, float]:
        result = await self._nvme_temp_over_time("min", node, days)

        return {r["metric"]["chip"]: float(r["value"][1]) for r in result}

    async def max_nvme_temp_over_time(self, node: str, days: int) -> dict[str, float]:
        result = await self._nvme_temp_over_time("max", node, days)

        return {r["metric"]["chip"]: float(r["value"][1]) for r in result}

    async def min_cpu_usage_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "min", self._cpu_usage_query(node), days
        )

    async def avg_cpu_usage_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "avg", self._cpu_usage_query(node), days
        )

    async def max_cpu_usage_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "max", self._cpu_usage_query(node), days
        )

    async def min_memory_usage_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "min", self._memory_usage_query(node), days
        )

    async def avg_memory_usage_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "avg", self._memory_usage_query(node), days
        )

    async def max_memory_usage_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "max", self._memory_usage_query(node), days
        )

    async def min_cpu_temp_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "min", self._cpu_max_temp_query(node), days
        )

    async def avg_cpu_temp_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "avg", self._cpu_max_temp_query(node), days
        )

    async def max_cpu_temp_over_time(self, node: str, days: int) -> float:
        return await self._aggregation_query_over_time(
            "max", self._cpu_max_temp_query(node), days
        )

    async def _query(self, promql: str) -> float:
        """For queries expecting one result."""
        result = await self._raw_query(promql)

        self._raise_error(result, promql)

        return float(result[0]["value"][1])

    async def _query_vector(self, promql: str) -> list[dict]:
        """For queries expecting multiple series of result."""
        result = await self._raw_query(promql)

        self._raise_error(result, promql)

        return result

    async def _raw_query(self, promql: str) -> list[dict]:
        response = await self._client.get("/api/v1/query", params={"query": promql})
        response.raise_for_status()
        data = response.json()
        return data["data"]["result"]

    async def _aggregation_query_over_time(
        self, aggregation: Aggregation, query: str, days: int
    ) -> float:
        return await self._query(f"{aggregation}_over_time(({query})[{days}d:])")

    def _cpu_usage_query(self, node: str) -> str:
        return f'100 - (avg(rate(node_cpu_seconds_total{{node="{node}", mode="idle"}}[5m])) * 100)'

    def _cpu_max_temp_query(self, node: str) -> str:
        return f'node_hwmon_temp_celsius{{node="{node}", chip="platform_coretemp_0"}}'

    def _memory_usage_query(self, node: str) -> str:
        return (
            f"(1 - ("
            f'node_memory_MemAvailable_bytes{{node="{node}"}} '
            f"/ "
            f'node_memory_MemTotal_bytes{{node="{node}"}}'
            f")) * 100"
        )

    async def _nvme_temp_over_time(
        self, aggregation: Aggregation, node: str, days: int
    ) -> list[dict]:
        query = f'{aggregation}_over_time((node_hwmon_temp_celsius{{node="{node}"}}* on(chip) group_left(chip_name)node_hwmon_chip_names{{node="{node}", chip=~"nvme_.*"}})[{days}d:])'
        return await self._query_vector(query)

    def _raise_error(self, result, promql: str) -> None:
        if not result:
            raise ValueError(f"No data returned for query: {promql}")

    async def close(self) -> None:
        await self._client.aclose()
