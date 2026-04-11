import asyncio
import httpx
import time
import statistics

API_URL = "http://127.0.0.1:8000"
CONCURRENT_REQUESTS = 50
TOTAL_REQUESTS = 200

async def hit_predict_endpoint(client, session_id):
    """Hits the ML prediction endpoint and measures latency."""
    payload = {
        "billed_amount": 1000 + (session_id % 100) * 50,
        "service_date": "2026-03-29"
    }
    start = time.perf_counter()
    try:
        response = await client.post(f"{API_URL}/api/predict", json=payload)
        latency = (time.perf_counter() - start) * 1000 # MS
        return latency if response.status_code == 200 else None
    except Exception:
        return None

async def run_stress_test():
    print(f"🚀 INITIATING STRESS TEST: {TOTAL_REQUESTS} requests, Concurrency={CONCURRENT_REQUESTS}")
    latencies = []
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for i in range(TOTAL_REQUESTS):
            tasks.append(hit_predict_endpoint(client, i))
            if len(tasks) >= CONCURRENT_REQUESTS:
                results = await asyncio.gather(*tasks)
                latencies.extend([r for r in results if r is not None])
                tasks = []
        
        if tasks:
            results = await asyncio.gather(*tasks)
            latencies.extend([r for r in results if r is not None])

    if latencies:
        print("\n--- RESULTS ---")
        print(f"Total Successful: {len(latencies)} / {TOTAL_REQUESTS}")
        print(f"Average Latency: {statistics.mean(latencies):.2f} ms")
        print(f"95th Percentile: {statistics.quantiles(latencies, n=20)[18]:.2f} ms")
        print(f"Success Rate: {(len(latencies)/TOTAL_REQUESTS)*100:.1f}%")
        print("--- QA_SIGN_OFF ---")

if __name__ == "__main__":
    asyncio.run(run_stress_test())
