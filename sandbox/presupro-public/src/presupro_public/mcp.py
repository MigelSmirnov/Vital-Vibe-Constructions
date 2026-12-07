from typing import Annotated, Any, Callable

from httpx import AsyncClient, RequestError
from mcp.server.fastmcp import FastMCP
from pydantic import Field


def register_calculation(server: FastMCP, current_api_client: Callable[[], AsyncClient]):
    """Supply a client authorized for the current call at the trusted API origin."""
    @server.tool()
    async def calculate_estimate(
        estimate_id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,128}$")],
        expected_revision: Annotated[int | None, Field(ge=0, strict=True)] = None,
    ) -> dict[str, Any]:
        """Calculate a saved fixed-price estimate. If incomplete, label known totals as partial and identify unpriced items."""
        try:
            response = await current_api_client().post(
                f"/estimates/{estimate_id}/calculate", json={"expected_revision": expected_revision},
                follow_redirects=False,
            )
        except RequestError:
            raise ValueError("Estimate service unavailable") from None
        if response.status_code != 200:
            messages = {401: "Authentication required", 403: "Access denied",
                        404: "Estimate not found", 409: "Estimate revision changed"}
            raise ValueError(messages.get(response.status_code, "Calculation unavailable"))
        return response.json()
