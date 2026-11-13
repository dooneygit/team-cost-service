from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.services import common


@pytest.fixture(autouse=True)
def deterministic_downstreams(monkeypatch: pytest.MonkeyPatch):
    """Tests run against reliable downstreams unless they opt into failures."""
    monkeypatch.setenv("SEED", "7")
    monkeypatch.setenv("FLAKY_RATE", "0")
    common.reset_rng()
    yield
    common.reset_rng()


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
