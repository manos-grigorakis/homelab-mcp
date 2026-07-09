import os

from contextlib import asynccontextmanager
from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse

from homelab_mcp.clients.prometheus_client import PrometheusClient
from homelab_mcp.services.metrics_service import MetricsService
from homelab_mcp.tools.server_tools import register_server_tools

from homelab_mcp.clients.kubernetes_client import KubernetesClient
from homelab_mcp.services.kubernetes_service import KubernetesService
from homelab_mcp.tools.kubernetes_tools import register_kubernetes_tools

from dotenv import load_dotenv

load_dotenv()


@asynccontextmanager
async def app_lifespan(app):
    try:
        yield
    finally:
        await prometheus.close()
        await kubernetes.close()


# Clients & Services
prometheus = PrometheusClient(base_url=os.environ["PROMETHEUS_BASE_URL"])
metrics_service = MetricsService(prometheus)

kubernetes = KubernetesClient(
    base_url=os.environ["KUBERNETES_BASE_URL"],
    auth_token=os.environ["KUBERNETES_AUTH_TOKEN"],
    ca_cert_path=os.environ["KUBERNETES_CA_CERT_PATH"],
)
kubernetes_service = KubernetesService(kubernetes)

mcp = FastMCP("Homelab-MCP-Server", lifespan=app_lifespan)

# Tools
register_server_tools(mcp, metrics_service)
register_kubernetes_tools(mcp, kubernetes_service)


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> PlainTextResponse:
    """MCP Server Health Check"""
    return PlainTextResponse("OK")


def main():
    mcp.run(transport="http", host="0.0.0.0", port=9000)


if __name__ == "__main__":
    main()
