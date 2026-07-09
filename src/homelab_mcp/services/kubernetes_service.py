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

    async def list_pods(self, namespace: str) -> dict[str, object]:
        result = await self._kubernetes.list_pods(namespace)

        pods = []

        for p in result:
            statuses = p["status"].get("containerStatuses", [])
            ready_count = sum(1 for c in statuses if c["ready"])
            restarts = sum(c["restartCount"] for c in statuses)

            pods.append(
                {
                    "name": p["metadata"]["name"],
                    "status": p["status"]["phase"],
                    "ready": f"{ready_count}/{len(statuses)}",
                    "restarts": restarts,
                    "node": p["spec"].get("nodeName"),
                }
            )

        return {"namespace": namespace, "pods": pods}
