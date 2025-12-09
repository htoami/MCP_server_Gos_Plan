"""Prometheus metrics для MCP инструментов."""

from prometheus_client import Counter

API_CALLS = Counter(
    "mcp_api_calls_total",
    "Total number of API calls made by MCP tools",
    ["service", "endpoint", "status"],
)
