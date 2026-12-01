import os
import time
import pytest

pytestmark = pytest.mark.nonfunctional

def test_repeated_home_requests(client, record_property):
    # A local sequential timing probe, not a load/stress benchmark.
    client.get("/")  # Warm up the template cache.
    start = time.perf_counter()
    for _ in range(20):
        assert client.get("/").status_code == 200
    average_ms = (time.perf_counter() - start) * 1000 / 20
    record_property("average_home_ms", round(average_ms, 3))
    print(f"Average local request: {average_ms:.3f} ms")
    # Only enforce a budget if the tester has explicitly specified one.
    budget = os.getenv("HOME_BUDGET_MS")
    if budget:
        assert average_ms <= float(budget)
