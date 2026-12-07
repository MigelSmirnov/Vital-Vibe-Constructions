"""Verify access tokens from a configured issuer with a pinned RSA public key."""
import hashlib
import hmac
import json

import jwt
from mcp.server.auth.provider import AccessToken


class DraftTokenVerifier:
    def __init__(self, issuer: str, resource: str, public_key: str, owner_key: bytes):
        if len(owner_key) < 32:
            raise ValueError("A persistent owner mapping key of at least 32 bytes is required")
        self.issuer = issuer
        self.resource = resource
        self.public_key = public_key
        self.owner_key = owner_key

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            claims = jwt.decode(token, self.public_key, algorithms=["RS256"],
                                audience=self.resource, issuer=self.issuer,
                                options={"require": ["exp", "sub", "iss", "aud", "client_id"]})
        except jwt.InvalidTokenError:
            return None
        scope = claims.get("scope", "")
        subject, client = claims["sub"], claims["client_id"]
        if not isinstance(scope, str) or not isinstance(client, str) or not client or not subject:
            return None
        identity = json.dumps([self.issuer, subject], separators=(",", ":")).encode()
        owner = hmac.new(self.owner_key, identity, hashlib.sha256).hexdigest()
        return AccessToken(token=token, client_id=client, subject=owner,
                           scopes=scope.split(), expires_at=int(claims["exp"]), resource=self.resource)
