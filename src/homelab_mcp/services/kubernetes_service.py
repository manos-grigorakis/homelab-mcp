from homelab_mcp.clients.kubernetes_client import KubernetesClient


class KubernetesService:
    def __init__(self, kubernetes: KubernetesClient) -> None:
        self._kubernetes = kubernetes

    async def list_namespaces(self) -> dict[str, list[str]]:
        result = await self._kubernetes.list_namespaces()

        namespaces = []

        for n in result:
            namespaces.append(n["metadata"]["name"])

        return {"namespaces": namespaces}
