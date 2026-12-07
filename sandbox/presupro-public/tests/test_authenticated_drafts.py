from decimal import Decimal
from pathlib import Path
import sys
import tempfile
import time
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import ASGITransport, AsyncClient
import jwt
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from presupro_public.draft_repository import DraftRepository
from presupro_public.identity import DraftTokenVerifier
from presupro_public.models import FixedLine
from presupro_public.runtime import create_app


class AuthenticatedDraftTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "drafts.sqlite3"
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        public_key = self.key.public_key().public_bytes(serialization.Encoding.PEM,
                                                        serialization.PublicFormat.SubjectPublicKeyInfo).decode()
        self.issuer = "https://issuer.example"
        self.url = "https://presupro.example/mcp"
        params = dict(issuer=self.issuer, resource=self.url, public_key=public_key, owner_key=b"x"*32)
        verifier = DraftTokenVerifier(**params)
        owner = (await verifier.verify_token(self.token())).subject
        repository = DraftRepository(self.database)
        zones = [[FixedLine(Decimal(1), Decimal(100)), FixedLine(Decimal(1), None)]]
        self.draft = repository.create(owner, zones, expires_at=int(time.time()) + 600)
        self.expired = repository.create(owner, zones, expires_at=int(time.time()) - 1)
        self.app = create_app(database=self.database, **params)

    def token(self, **overrides):
        claims = dict(iss=self.issuer, aud=self.url, sub="alice", exp=int(time.time())+600,
                      scope="drafts:read", client_id="assistant")
        return jwt.encode({**claims, **overrides}, self.key, algorithm="RS256")

    def client(self, token):
        headers = {} if token is None else {"Authorization": f"Bearer {token}"}
        return AsyncClient(transport=ASGITransport(app=self.app), headers=headers)

    async def calculate(self, token, draft):
        async with self.client(token) as client:
            async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                async with ClientSession(reader, writer) as session:
                    await session.initialize()
                    return await session.call_tool("calculate_estimate", {"estimate_id": draft})

    async def test_owner_foreign_and_expired_draft(self):
        async with self.app.router.lifespan_context(self.app):
            own = await self.calculate(self.token(), self.draft)
            self.assertFalse(own.isError)
            self.assertEqual(own.structuredContent["known_totals"]["gross"], "121.00")
            self.assertFalse(own.structuredContent["complete"])
            for token, draft in [(self.token(sub="bob"), self.draft), (self.token(), self.expired)]:
                result = await self.calculate(token, draft)
                self.assertTrue(result.isError)
                self.assertIn("Estimate not found", result.content[0].text)

    async def test_http_token_checks(self):
        async with self.app.router.lifespan_context(self.app):
            for token, expected in [(None, 401), (self.token(exp=1), 401),
                                    (self.token(aud="https://other.example"), 401),
                                    (self.token(iss="https://other.example"), 401),
                                    (self.token(scope="other"), 403)]:
                async with self.client(token) as client:
                    response = await client.post(self.url, json={})
                    self.assertEqual(response.status_code, expected)

    async def test_create_then_calculate(self):
        args = {"request_id": "c1aa89a1-2be2-4421-b143-1ab98c3ce681", "zones": [[
            {"kind": "material", "name": "Tile", "unit": "m2", "quantity": "2",
             "user_net_unit_price_eur": "50"},
            {"kind": "labor", "name": "Install", "unit": "h", "quantity": "1"}]]}
        async with self.app.router.lifespan_context(self.app):
            async with self.client(self.token(scope="drafts:read drafts:write")) as client:
                async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                    async with ClientSession(reader, writer) as session:
                        await session.initialize()
                        created = await session.call_tool("create_estimate", args)
                        self.assertFalse(created.isError)
                        draft = created.structuredContent
                        replay = await session.call_tool("create_estimate", args)
                        self.assertEqual(replay.structuredContent, draft)
                        result = await session.call_tool("calculate_estimate", {
                            "estimate_id": draft["estimate_id"], "expected_revision": draft["revision"]})
                        self.assertEqual(result.structuredContent["known_totals"]["gross"], "121.00")
                        self.assertEqual(result.structuredContent["unpriced_items"], [
                            {"zone_index": 0, "item_index": 1, "reason": "missing_price"}])
                        args["zones"][0][0]["quantity"] = "3"
                        conflict = await session.call_tool("create_estimate", args)
                        self.assertTrue(conflict.isError)
                        self.assertIn("conflict", conflict.content[0].text)
                        args["zones"][0][1]["user_net_unit_price_eur"] = "50"
                        invalid = await session.call_tool("create_estimate", args)
                        self.assertTrue(invalid.isError)
                        del args["zones"][0][1]["user_net_unit_price_eur"]
            async with self.client(self.token()) as client:
                async with streamable_http_client(self.url, http_client=client) as (reader, writer, _):
                    async with ClientSession(reader, writer) as session:
                        await session.initialize()
                        denied = await session.call_tool("create_estimate", args)
                        self.assertTrue(denied.isError)
                        self.assertIn("write access required", denied.content[0].text)
