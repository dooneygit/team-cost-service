"""Shared plumbing for the mocked downstream services."""

from __future__ import annotations

import asyncio
import logging
import os
import random
import time

logger = logging.getLogger("downstream")

MIN_LATENCY_S = 0.15
MAX_LATENCY_S = 0.25

DEFAULT_SEED = 1337
DEFAULT_FLAKY_RATE = 0.10


class DownstreamError(RuntimeError):
    """Raised when a mocked downstream dependency fails."""


_rng: random.Random | None = None
_rng_seed: int | None = None


def _rng_for_env() -> random.Random:
    global _rng, _rng_seed
    seed = int(os.getenv("SEED", str(DEFAULT_SEED)))
    if _rng is None or _rng_seed != seed:
        _rng = random.Random(seed)
        _rng_seed = seed
    return _rng


def reset_rng() -> None:
    """Rewind the shared RNG so a run is reproducible from the current SEED."""
    global _rng, _rng_seed
    _rng = None
    _rng_seed = None


def _flaky_rate() -> float:
    return float(os.getenv("FLAKY_RATE", str(DEFAULT_FLAKY_RATE)))


async def remote_call(service: str, operation: str) -> None:
    """Simulate one network round trip to `service`."""
    rng = _rng_for_env()
    latency_s = rng.uniform(MIN_LATENCY_S, MAX_LATENCY_S)
    fails = rng.random() < _flaky_rate()

    started = time.perf_counter()
    await asyncio.sleep(latency_s)
    elapsed_ms = (time.perf_counter() - started) * 1000.0

    logger.info(
        "downstream service=%s op=%s elapsed_ms=%.1f status=%s",
        service,
        operation,
        elapsed_ms,
        "error" if fails else "ok",
    )

    if fails:
        raise DownstreamError(f"{service}.{operation} is temporarily unavailable")
