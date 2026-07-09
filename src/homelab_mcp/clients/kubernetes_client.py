import httpx


class KubernetesClient:
    def __init__(self, base_url: str, auth_token: str, ca_cert_path: str) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {auth_token}"},
            verify=ca_cert_path,
        )

    async def list_namespaces(self):
        return await self._get("/namespaces")

    async def list_pods(self, namespace: str):
        return await self._get(f"/namespaces/{namespace}/pods")

    async def _get(self, path: str) -> list[dict]:
        response = await self._client.get(f"api/v1{path}")
        response.raise_for_status()

        data = response.json()
        return data["items"]

    async def close(self) -> None:
        await self._client.aclose()
