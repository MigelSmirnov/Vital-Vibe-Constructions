"""ASGI application factory for the authenticated PresuPro MCP endpoint."""
from contextlib import asynccontextmanager
import os
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from presupro_public.api import calculation_router, creation_router
from presupro_public.draft_repository import DraftRepository
from presupro_public.identity import DraftTokenVerifier
from presupro_public.mcp import register_calculation, register_creation


def current_owner() -> str:
    token = get_access_token()
    if token is None or not token.subject or "drafts:read" not in token.scopes:
        raise HTTPException(403, "Draft read access required")
    return token.subject


def current_write_owner() -> str:
    owner = current_owner()
    if "drafts:write" not in get_access_token().scopes:
        raise HTTPException(403, "Draft write access required")
    return owner


def create_app(*, issuer: str, resource: str, public_key: str, owner_key: bytes, database: Path):
    address = urlsplit(resource)
    if (address.scheme != "https" or not address.hostname or address.username is not None
            or address.path != "/mcp" or address.query or address.fragment
            or urlsplit(issuer).scheme != "https"):
        raise ValueError("Configure an HTTPS issuer and an HTTPS resource ending in /mcp")
    verifier = DraftTokenVerifier(issuer, resource, public_key, owner_key)
    repo = DraftRepository(database)
    router = calculation_router(current_owner, repo.load_active)
    creation = creation_router(current_write_owner, repo.create_once)
    api = FastAPI(routes=[*router.routes, *creation.routes])
    client = AsyncClient(transport=ASGITransport(app=api), base_url="https://presupro.internal")

    server = FastMCP("PresuPro", token_verifier=verifier, stateless_http=True, json_response=True,
                     auth=AuthSettings(issuer_url=issuer, resource_server_url=resource,
                                       required_scopes=["drafts:read"]),
                     transport_security=TransportSecuritySettings(
                         allowed_hosts=[address.netloc], allowed_origins=[f"https://{address.netloc}"]))
    register_calculation(server, lambda: client)
    register_creation(server, lambda: client)
    app = server.streamable_http_app()
    original_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def with_client(app):
        async with client, original_lifespan(app):
            yield

    app.router.lifespan_context = with_client
    return app


def from_environment():
    """Uvicorn --factory entry point. Key files are supplied by the operator."""
    return create_app(
        issuer=os.environ["PRESUPRO_ISSUER"],
        resource=os.environ["PRESUPRO_RESOURCE"],
        public_key=Path(os.environ["PRESUPRO_PUBLIC_KEY_FILE"]).read_text(),
        owner_key=Path(os.environ["PRESUPRO_OWNER_KEY_FILE"]).read_bytes(),
        database=Path(os.environ["PRESUPRO_DRAFT_DB"]),
    )
