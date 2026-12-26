r"""Runner reproducible de Benchmark API para Fase 6 (sobre BD dedicada `rl_bench`).

Mide por endpoint:
- p50 / p95 / p99 / avg latencia (ms)
- req/s (throughput secuencial)
- SQL queries promedio por request
- RSS RAM del proceso (MB)

Uso:
    $env:DATABASE_NAME="rl_bench"
    .\.venv\Scripts\python.exe scripts/bench/run_api_benchmark.py --scenario baseline_drf
"""

import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

if os.getenv("DATABASE_NAME") != "rl_bench":
    print("[ABORT] Define DATABASE_NAME=rl_bench para ejecutar este benchmark.", file=sys.stderr)
    sys.exit(1)

import django  # noqa: E402

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import connection, reset_queries  # noqa: E402
from django.test.utils import CaptureQueriesContext  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402

from core.models import DataSource, DataSourceField, DataSourceStructure, User  # noqa: E402


def percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    idx = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = int(idx)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = idx - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def measure_endpoint(client: APIClient, name: str, path: str, iterations: int = 20):
    # Warm-up
    warm = client.get(path)
    if warm.status_code != 200:
        return {
            "name": name,
            "path": path,
            "status_code": warm.status_code,
            "error": warm.content[:200].decode("utf-8", errors="ignore"),
        }

    # Capture SQL count on 1 representative call
    with CaptureQueriesContext(connection) as ctx:
        r_sql = client.get(path)
    sql_count = len(ctx)
    payload_bytes = len(r_sql.content)

    times_ms = []
    t_total_0 = time.perf_counter()
    for _ in range(iterations):
        t0 = time.perf_counter()
        resp = client.get(path)
        dt = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code == 200, f"{path} returned {resp.status_code}"
        times_ms.append(dt)
    total_s = time.perf_counter() - t_total_0

    times_ms.sort()
    return {
        "name": name,
        "path": path,
        "status_code": 200,
        "iterations": iterations,
        "sql_queries": sql_count,
        "payload_bytes": payload_bytes,
        "p50_ms": round(percentile(times_ms, 50), 2),
        "p95_ms": round(percentile(times_ms, 95), 2),
        "p99_ms": round(percentile(times_ms, 99), 2),
        "avg_ms": round(statistics.mean(times_ms), 2),
        "req_per_s": round(iterations / total_s, 2),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default="baseline_drf", help="Nombre del escenario a registrar")
    parser.add_argument("--iterations", type=int, default=20, help="Iteraciones por endpoint")
    args = parser.parse_args()

    sample_ds = DataSource.objects.filter(code__startswith="DS-BENCH-").order_by("id").first()
    reader = User.objects.get(username="bench_user_01")
    admin = User.objects.get(username="bench_admin")

    counts = {
        "datasources": DataSource.objects.count(),
        "structures": DataSourceStructure.objects.count(),
        "fields": DataSourceField.objects.count(),
    }
    print(f"=== BENCHMARK '{args.scenario}' | Dataset: {counts} ===")

    reader_client = APIClient()
    reader_client.force_authenticate(user=reader)
    admin_client = APIClient()
    admin_client.force_authenticate(user=admin)

    benchmarks = [
        (reader_client, "datasources_list_reader", "/api/datasources/?page=1&page_size=50"),
        (admin_client, "datasources_list_admin", "/api/datasources/?page=1&page_size=50"),
        (reader_client, "structures_list_reader", "/api/datasourcestructures/?page=1&page_size=50"),
        (reader_client, "fields_list_reader", "/api/datasourcefields/?page=1&page_size=50"),
        (reader_client, "global_search_reader", "/api/search/?q=cliente"),
        (admin_client, "datasource_lineage_admin", f"/api/datasources/{sample_ds.id}/lineage/"),
    ]

    results = []
    for cli, label, path in benchmarks:
        res = measure_endpoint(cli, label, path, iterations=args.iterations)
        results.append(res)
        if res.get("status_code") == 200:
            print(
                f"  {label:28s} | SQL={res['sql_queries']:3d} | "
                f"p50={res['p50_ms']:7.2f}ms | p95={res['p95_ms']:7.2f}ms | "
                f"{res['req_per_s']:6.2f} req/s | {res['payload_bytes']/1024:5.1f} KB"
            )
        else:
            print(f"  {label:28s} | ERR {res['status_code']}: {res.get('error')}")

    out_dir = BASE_DIR.parent / "tmp" / "bench_results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{args.scenario}.json"
    out_file.write_text(
        json.dumps({"scenario": args.scenario, "dataset": counts, "results": results}, indent=2),
        encoding="utf-8",
    )
    print(f"\n[SAVED] {out_file}")


if __name__ == "__main__":
    main()
