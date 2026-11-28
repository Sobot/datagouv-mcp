from mcp.server.fastmcp import FastMCP

from helpers import env_config
from tools.get_dataservice_info import register_get_dataservice_info_tool
from tools.get_dataservice_openapi_spec import (
    register_get_dataservice_openapi_spec_tool,
)
from tools.get_dataset_info import register_get_dataset_info_tool
from tools.get_metrics import register_get_metrics_tool
from tools.get_resource_info import register_get_resource_info_tool
from tools.list_dataset_resources import register_list_dataset_resources_tool
from tools.query_resource_data import register_query_resource_data_tool
from tools.search_dataservices import register_search_dataservices_tool
from tools.search_datasets import register_search_datasets_tool
from tools.search_organizations import register_search_organizations_tool

# Tools that cannot work without a given API. They are hidden when the
# current environment does not provide that API (e.g. DATAGOUV_API_ENV=rs).
_TOOLS_REQUIRING_API = {
    "query_resource_data": "tabular_api",
    "get_metrics": "metrics_api",
}

# Description rewrites applied when the hidden tools above are removed, so the
# remaining tools don't point the model to tools that no longer exist.
_NO_TABULAR_REWRITES = [
    (
        (
            "Returns format, size, MIME type, URL, and checks Tabular API availability.\n"
            "Helps decide whether to use query_resource_data (if Tabular API is available)\n"
            "or fetch the raw file URL directly for unsupported formats or large files."
        ),
        (
            "Returns format, size, MIME type, URL, and the parent dataset.\n"
            "Fetch the raw file URL directly to read the file contents."
        ),
    ),
    (
        "search_datasets → list_dataset_resources → query_resource_data.",
        "search_datasets → list_dataset_resources → fetch the resource URL directly.",
    ),
    (
        (
            "Next step: use query_resource_data for CSV/XLSX files via the Tabular API,\n"
            "or fetch the resource URL directly for other formats (JSON, JSONL) or large datasets."
        ),
        "Next step: fetch the resource URL directly to read the file contents.",
    ),
]

_SERBIAN_SEARCH_NOTE = (
    "\n\nContent on data.gov.rs is in Serbian, mostly in Cyrillic script: write "
    'queries in Serbian Cyrillic (e.g. "буџет", not "budzet" or "budget"), '
    "otherwise the search usually returns zero results."
)


def _adapt_to_platform(mcp: FastMCP) -> None:
    """Hide unsupported tools and adapt descriptions to the current platform."""
    for tool_name, api_name in _TOOLS_REQUIRING_API.items():
        if not env_config.has_api(api_name):
            mcp.remove_tool(tool_name)

    platform = env_config.get_platform_name()
    # FastMCP has no public API to update a registered tool's description.
    for tool in mcp._tool_manager.list_tools():
        description = tool.description or ""
        if not env_config.has_api("tabular_api"):
            for old, new in _NO_TABULAR_REWRITES:
                description = description.replace(old, new)
        description = description.replace("data.gouv.fr", platform)
        if env_config.get_env_name() == "rs":
            description = description.replace(
                '"données" or "fichier"', '"подаци" or "фајл"'
            )
            if tool.name.startswith("search_"):
                description = description.rstrip() + _SERBIAN_SEARCH_NOTE
        tool.description = description


def register_tools(mcp: FastMCP) -> None:
    """Register all MCP tools with the provided FastMCP instance."""
    register_search_datasets_tool(mcp)
    register_search_organizations_tool(mcp)
    register_search_dataservices_tool(mcp)
    register_get_dataservice_info_tool(mcp)
    register_get_dataservice_openapi_spec_tool(mcp)
    register_query_resource_data_tool(mcp)
    register_get_dataset_info_tool(mcp)
    register_list_dataset_resources_tool(mcp)
    register_get_resource_info_tool(mcp)
    register_get_metrics_tool(mcp)
    _adapt_to_platform(mcp)
