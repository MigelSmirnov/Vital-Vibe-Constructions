import sys
import unittest
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from mcp.server.fastmcp import FastMCP
from mcp.shared.memory import create_connected_server_and_client_session

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from presupro_public.api import calculation_router
from presupro_public.calculation import FixedLine
from presupro_public.estimate_service import FixedDraft
from presupro_public.mcp import register_calculation


class CalculationToolTests(unittest.IsolatedAsyncioTestCase):
    async def test_protocol_to_api(self):
        owner = "test-owner"
        drafts = {}
        app = FastAPI()
        app.include_router(calculation_router(lambda: owner, lambda who, key: drafts.get((who, key))))
        server = FastMCP("PresuPro")
        async with AsyncClient(transport=ASGITransport(app=app), base_url="https://test.invalid") as client:
            register_calculation(server, lambda: client)
            async with create_connected_server_and_client_session(server) as session:
                tool, = (await session.list_tools()).tools
                self.assertEqual(tool.name, "calculate_estimate")
                self.assertEqual(set(tool.inputSchema["properties"]), {"estimate_id", "expected_revision"})
                args = {"estimate_id": "draft", "expected_revision": 1}
                for price, gross in [(None, "121.00"), (Decimal(50), "181.50"), (Decimal(0), "121.00")]:
                    drafts[(owner, "draft")] = FixedDraft(1, [[FixedLine(Decimal(1), Decimal(100)),
                                                              FixedLine(Decimal(1), price)]])
                    result = await session.call_tool(tool.name, args)
                    self.assertFalse(result.isError)
                    data = result.structuredContent
                    self.assertEqual(data["revision"], 1)
                    self.assertEqual(data["known_totals"]["gross"], gross)
                    self.assertEqual(data["complete"], price is not None)
                    self.assertEqual(data["unpriced_items"], [] if price is not None else [
                        {"zone_index": 0, "item_index": 1, "reason": "missing_price"}])
                conflict = await session.call_tool(tool.name, {**args, "expected_revision": 2})
                self.assertTrue(conflict.isError)
                self.assertIn("revision changed", conflict.content[0].text)
                owner = "other-owner"
                foreign = await session.call_tool(tool.name, args)
                self.assertTrue(foreign.isError)
                self.assertIn("Estimate not found", foreign.content[0].text)
