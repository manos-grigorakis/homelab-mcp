import httpx


class PrometheusClient:

    def __init__(self, base_url: str):
        self._client = httpx.AsyncClient(base_url=base_url)

    async def cpu_usage(self, node: str):
        return await self._query(
            f'100 - (avg(rate(node_cpu_seconds_total{{node="{node}", mode="idle"}}[5m])) * 100)'
        )

    async def memory_usage(self, node: str):
        return await self._query(
            f'(1 - (node_memory_MemAvailable_bytes{{node="{node}"}} / node_memory_MemTotal_bytes{{node="{node}"}})) * 100'
        )

    async def _query(self, promql: str) -> float:
        response = await self._client.get("/api/v1/query", params={"query": promql})
        response.raise_for_status()
        data = response.json()
        result = data["data"]["result"]

        if not result:
            raise ValueError(f"No data returned for query: {promql}")

        return float(result[0]["value"][1])

    async def close(self):
        await self._client.aclose()
