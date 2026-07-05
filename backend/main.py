import asyncio
import time
import statistics
from fastapi import FastAPI
from pydantic import BaseModel
import httpx

app = FastAPI(title="API Tester")


class TestRequest(BaseModel):
    url: str
    method: str = "GET"
    headers: dict = {}
    body: str | None = None
    concurrency: int = 10


class TestResult(BaseModel):
    min: float
    max: float
    avg: float
    p95: float
    histogram: list[dict]
    total_requests: int
    errors: int


@app.post("/api/test")
async def run_test(req: TestRequest) -> TestResult:
    async def single(client: httpx.AsyncClient) -> tuple[float, bool]:
        start = time.monotonic()
        try:
            kwargs = dict(url=req.url, headers=req.headers, timeout=30)
            if req.body and req.method.upper() in ("POST", "PUT", "PATCH"):
                kwargs["content"] = req.body
            await client.request(req.method, **kwargs)
            elapsed = time.monotonic() - start
            return elapsed, False
        except Exception:
            elapsed = time.monotonic() - start
            return elapsed, True

    async with httpx.AsyncClient() as client:
        tasks = [single(client) for _ in range(req.concurrency)]
        results = await asyncio.gather(*tasks)

    latencies = [r[0] for r in results]
    errors = sum(1 for r in results if r[1])

    latencies.sort()
    n = len(latencies)
    p95 = latencies[int(n * 0.95)] if n else 0

    bins = [0, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, float("inf")]
    hist = []
    for i in range(len(bins) - 1):
        lo, hi = bins[i], bins[i + 1]
        count = sum(1 for l in latencies if lo <= l < hi)
        label = f"{lo * 1000:.0f}–{hi * 1000:.0f}ms" if hi < float("inf") else f">{lo * 1000:.0f}ms"
        hist.append({"bucket": label, "count": count})

    return TestResult(
        min=min(latencies),
        max=max(latencies),
        avg=statistics.mean(latencies),
        p95=p95,
        histogram=hist,
        total_requests=n,
        errors=errors,
    )
