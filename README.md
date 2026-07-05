# API Tester

Concurrent HTTP load testing tool with histogram-based latency analysis.

## Methodology

- Sends `concurrency` number of **asynchronous** requests via `httpx`
- Measures wall-clock latency per request using `time.monotonic()`
- Returns min, max, avg, p95 latency alongside a histogram

## API

```
POST /api/test
{"url": "https://api.example.com", "method": "GET", "concurrency": 20}
```

## Histogram buckets

Requests are binned into latency ranges (0–50ms, 50–100ms, 100–200ms, etc.)
so you can visualize the distribution at a glance.

## Tech

- **FastAPI** + **httpx** – async HTTP client
- **asyncio.gather** – concurrent execution
- **statistics** – built-in stats library
