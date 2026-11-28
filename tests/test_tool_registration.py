"""Tests for environment-dependent tool registration."""

import pytest
from mcp.server.fastmcp import FastMCP

from tools import register_tools

HIDDEN_WITHOUT_SECONDARY_APIS = {"query_resource_data", "get_metrics"}


async def _list_tools(monkeypatch, env: str) -> dict[str, str]:
    monkeypatch.setenv("DATAGOUV_API_ENV", env)
    mcp = FastMCP("test")
    register_tools(mcp)
    return {t.name: t.description or "" for t in await mcp.list_tools()}


@pytest.mark.asyncio
async def test_prod_registers_all_tools(monkeypatch):
    tools = await _list_tools(monkeypatch, "prod")
    assert len(tools) == 10
    assert HIDDEN_WITHOUT_SECONDARY_APIS <= tools.keys()
    assert "data.gouv.fr" in tools["search_datasets"]


@pytest.mark.asyncio
async def test_rs_hides_tools_and_adapts_descriptions(monkeypatch):
    tools = await _list_tools(monkeypatch, "rs")
    assert len(tools) == 8
    assert "Tabular" not in tools["get_resource_info"]
    assert not HIDDEN_WITHOUT_SECONDARY_APIS & tools.keys()
    for name, description in tools.items():
        assert "data.gouv.fr" not in description, name
        for hidden in HIDDEN_WITHOUT_SECONDARY_APIS:
            assert hidden not in description, f"{name} mentions {hidden}"
    assert "Cyrillic" in tools["search_datasets"]
