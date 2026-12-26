r"""Escenario C: Benchmark FastAPI + Django ORM sobre BD dedicada `rl_bench`.

Reutiliza exactamente la misma lógica de visibilidad (`filter_visible_datasources`)
y los mismos modelos Django sobre PostgreSQL, midiendo serialización directa
con FastAPI + Pydantic/JSONResponse frente a DRF.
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

from django.db import connection  # noqa: E402
from django.db.models import Q  # noqa: E402
from django.test.utils import CaptureQueriesContext  # noqa: E402
from fastapi import FastAPI, Header, Query  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from core.models import (  # noqa: E402
    DataDomain,
    DataSource,
    DataSourceField,
    DataSourceRelation,
    DataSourceStructure,
    GlossaryTerm,
    Organization,
    User,
)
from core.utils.datasource_visibility import filter_visible_datasources  # noqa: E402

app = FastAPI(title="RL Catalog Benchmark FastAPI+Django")


def _get_user(username: str) -> User:
    return User.objects.get(username=username)


@app.get("/api/datasources/")
def list_datasources(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    x_bench_user: str = Header("bench_user_01"),
):
    user = _get_user(x_bench_user)
    qs = (
        filter_visible_datasources(DataSource.objects.exclude(status="DELETED"), user)
        .order_by("id")
    )
    total = qs.count()
    offset = (page - 1) * page_size
    items = list(
        qs.values("id", "code", "name", "description", "status", "created_at")[
            offset : offset + page_size
        ]
    )
    return {"count": total, "results": items}


@app.get("/api/datasourcestructures/")
def list_structures(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    x_bench_user: str = Header("bench_user_01"),
):
    user = _get_user(x_bench_user)
    visible_ds = filter_visible_datasources(DataSource.objects.all(), user)
    qs = DataSourceStructure.objects.filter(datasource__in=visible_ds).order_by("id")
    total = qs.count()
    offset = (page - 1) * page_size
    items = list(
        qs.values("id", "datasource_id", "name", "path", "kind", "created_at")[
            offset : offset + page_size
        ]
    )
    return {"count": total, "results": items}


@app.get("/api/datasourcefields/")
def list_fields(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    x_bench_user: str = Header("bench_user_01"),
):
    user = _get_user(x_bench_user)
    visible_ds = filter_visible_datasources(DataSource.objects.all(), user)
    qs = DataSourceField.objects.filter(structure__datasource__in=visible_ds).order_by("id")
    total = qs.count()
    offset = (page - 1) * page_size
    items = list(
        qs.values(
            "id",
            "structure_id",
            "name",
            "data_type",
            "is_nullable",
            "is_primary_key",
            "is_foreign_key",
            "sort_order",
        )[offset : offset + page_size]
    )
    return {"count": total, "results": items}


@app.get("/api/search/")
def global_search(
    q: str = Query(..., min_length=1),
    x_bench_user: str = Header("bench_user_01"),
):
    user = _get_user(x_bench_user)
    ds_qs = filter_visible_datasources(
        DataSource.objects.filter(
            Q(name__icontains=q) | Q(code__icontains=q) | Q(description__icontains=q)
        ).select_related("data_source_type", "visibility_level"),
        user,
    )
    ds_items = list(ds_qs.values("id", "code", "name", "status")[:10])
    orgs = list(
        Organization.objects.filter(
            Q(name__icontains=q) | Q(code__icontains=q) | Q(description__icontains=q)
        ).values("code", "name")[:10]
    )
    domains = list(
        DataDomain.objects.filter(
            Q(name__icontains=q) | Q(code__icontains=q) | Q(description__icontains=q)
        ).values("code", "name", "icon")[:10]
    )
    glossary = list(
        GlossaryTerm.objects.filter(
            Q(name__icontains=q) | Q(definition__icontains=q)
        )
        .select_related("glossary")
        .values("code", "name", "glossary__code")[:10]
    )
    return {
        "datasources": ds_items,
        "organizations": orgs,
        "domains": domains,
        "glossary": glossary,
        "total": len(ds_items) + len(orgs) + len(domains) + len(glossary),
    }


@app.get("/api/datasources/{ds_id}/lineage/")
def datasource_lineage(ds_id: int, x_bench_user: str = Header("bench_admin")):
    ds = DataSource.objects.select_related("data_source_type").get(pk=ds_id)
    relations = DataSourceRelation.objects.filter(
        Q(from_datasource=ds) | Q(to_datasource=ds)
    ).select_related("from_datasource__data_source_type", "to_datasource__data_source_type")
    nodes = {
        str(ds.code): {
            "id": str(ds.code),
            "label": ds.name,
            "type": ds.data_source_type.name if ds.data_source_type else "Source",
        }
    }
    edges = []
    for rel in relations:
        for ref in (rel.from_datasource, rel.to_datasource):
            if str(ref.code) not in nodes:
                nodes[str(ref.code)] = {
                    "id": str(ref.code),
                    "label": ref.name,
                    "type": ref.data_source_type.name if ref.data_source_type else "Source",
                }
        edges.append(
            {
                "id": f"edge-{rel.id}",
                "source": str(rel.from_datasource.code),
                "target": str(rel.to_datasource.code),
                "label": rel.get_relation_type_display(),
            }
        )
    return {"nodes": list(nodes.values()), "edges": edges}


def percentile(sorted_vals, pct):
    idx = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = int(idx)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = idx - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def measure_endpoint(client: TestClient, name: str, path: str, user_header: str, iterations: int):
    headers = {"x-bench-user": user_header}
    warm = client.get(path, headers=headers)
    assert warm.status_code == 200, f"{path} -> {warm.status_code}: {warm.text[:200]}"

    with CaptureQueriesContext(connection) as ctx:
        r_sql = client.get(path, headers=headers)
    sql_count = len(ctx)
    payload_bytes = len(r_sql.content)

    times_ms = []
    t_total_0 = time.perf_counter()
    for _ in range(iterations):
        t0 = time.perf_counter()
        resp = client.get(path, headers=headers)
        dt = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code == 200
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
    parser.add_argument("--iterations", type=int, default=20)
    args = parser.parse_args()

    sample_ds = DataSource.objects.filter(code__startswith="DS-BENCH-").order_by("id").first()
    counts = {
        "datasources": DataSource.objects.count(),
        "structures": DataSourceStructure.objects.count(),
        "fields": DataSourceField.objects.count(),
    }
    print(f"=== BENCHMARK 'fastapi_django' | Dataset: {counts} ===")

    client = TestClient(app)
    cases = [
        ("datasources_list_reader", "/api/datasources/?page=1&page_size=50", "bench_user_01"),
        ("datasources_list_admin", "/api/datasources/?page=1&page_size=50", "bench_admin"),
        ("structures_list_reader", "/api/datasourcestructures/?page=1&page_size=50", "bench_user_01"),
        ("fields_list_reader", "/api/datasourcefields/?page=1&page_size=50", "bench_user_01"),
        ("global_search_reader", "/api/search/?q=cliente", "bench_user_01"),
        ("datasource_lineage_admin", f"/api/datasources/{sample_ds.id}/lineage/", "bench_admin"),
    ]

    results = []
    for label, path, user_h in cases:
        res = measure_endpoint(client, label, path, user_h, args.iterations)
        results.append(res)
        print(
            f"  {label:28s} | SQL={res['sql_queries']:3d} | "
            f"p50={res['p50_ms']:7.2f}ms | p95={res['p95_ms']:7.2f}ms | "
            f"{res['req_per_s']:6.2f} req/s | {res['payload_bytes']/1024:5.1f} KB"
        )

    out_dir = BASE_DIR.parent / "tmp" / "bench_results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "fastapi_django.json"
    out_file.write_text(
        json.dumps({"scenario": "fastapi_django", "dataset": counts, "results": results}, indent=2),
        encoding="utf-8",
    )
    print(f"\n[SAVED] {out_file}")


if __name__ == "__main__":
    main()
