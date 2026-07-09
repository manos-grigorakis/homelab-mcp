from fastmcp import FastMCP

from homelab_mcp.services.kubernetes_service import KubernetesService


def register_kubernetes_tools(mcp: FastMCP, service: KubernetesService):
    @mcp.tool(tags={"kubernetes"})
    async def kubernetes_list_namespaces():
        """Lists all the namespaces from the Kubernetes cluster."""
        return await service.list_namespaces()

    @mcp.tool(tags={"kubernetes"})
    async def kubernetes_list_pods_by_namespace(namespace: str):
        """Lists all the pods from the Kubernetes cluster in the selected namespace."""
        return await service.list_pods(namespace)
