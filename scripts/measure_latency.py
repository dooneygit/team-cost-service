"""Measure latency and error rate of the team cost endpoint.

Usage (with uvicorn already running):
    python scripts/measure_latency.py --n 10 --team team-1
"""

from __future__ import annotations

import argparse
import asyncio
import time

import httpx


async def one_request(client: httpx.AsyncClient, path: str) -> tuple[float, bool]:
    started = time.perf_counter()
    try:
        response = await client.get(path)
        ok = response.status_code == 200
    except httpx.HTTPError:
        ok = False
    return (time.perf_counter() - started) * 1000.0, ok


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = min(int(round(fraction * (len(ordered) - 1))), len(ordered) - 1)
    return ordered[index]


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--team", default="team-1")
    parser.add_argument("--n", type=int, default=10)
    parser.add_argument("--currency", default=None)
    args = parser.parse_args()

    path = f"/teams/{args.team}/costs"
    if args.currency:
        path += f"?currency={args.currency}"

    async with httpx.AsyncClient(base_url=args.base_url, timeout=60.0) as client:
        samples: list[float] = []
        failures = 0
        for i in range(args.n):
            elapsed_ms, ok = await one_request(client, path)
            samples.append(elapsed_ms)
            failures += 0 if ok else 1
            print(f"  [{i + 1:>2}/{args.n}] {elapsed_ms:8.1f} ms  {'ok' if ok else 'ERROR'}")

    print()
    print(f"GET {path}  n={args.n}")
    print(f"  p50        {percentile(samples, 0.50):8.1f} ms")
    print(f"  p95        {percentile(samples, 0.95):8.1f} ms")
    print(f"  max        {max(samples):8.1f} ms")
    print(f"  error rate {failures / args.n:8.1%}")


if __name__ == "__main__":
    asyncio.run(main())
