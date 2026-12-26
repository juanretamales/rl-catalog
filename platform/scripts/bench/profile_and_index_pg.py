r"""Fase 6.5: Perfilado EXPLAIN (ANALYZE, BUFFERS) y aplicación de índices en `rl_bench`."""

import os
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

if os.getenv("DATABASE_NAME") != "rl_bench":
    print("[ABORT] Define DATABASE_NAME=rl_bench para ejecutar este script.", file=sys.stderr)
    sys.exit(1)

import django  # noqa: E402

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import connection  # noqa: E402
from django.db.models import Q  # noqa: E402
from core.models import DataSource, DataSourceField, User  # noqa: E402
from core.utils.datasource_visibility import filter_visible_datasources  # noqa: E402


def explain_qs(label, qs):
    sql, params = qs.query.sql_with_params()
    with connection.cursor() as cur:
        cur.execute(f"EXPLAIN (ANALYZE, BUFFERS) {sql}", params)
        lines = [r[0] for r in cur.fetchall()]
    exec_line = next((l for l in lines if "Execution Time:" in l), "")
    plan_line = next((l for l in lines if "Planning Time:" in l), "")
    print(f"  [{label}] {plan_line.strip()} | {exec_line.strip()}")
    return lines


def main():
    reader = User.objects.get(username="bench_user_01")
    visible_ds = filter_visible_datasources(DataSource.objects.all(), reader)

    q_fields = DataSourceField.objects.filter(structure__datasource__in=visible_ds).order_by("id")[:50]
    q_search = filter_visible_datasources(
        DataSource.objects.filter(
            Q(name__icontains="cliente") | Q(code__icontains="cliente") | Q(description__icontains="cliente")
        ),
        reader,
    )[:10]

    print("=== EXPLAIN ANALYZE ANTES DE INDICES ===")
    explain_qs("fields_page_50_before", q_fields)
    explain_qs("search_icontains_before", q_search)

    print("\n=== APLICANDO INDICES FASE 6.5 EN rl_bench ===")
    sql_path = Path(__file__).with_name("phase6_5_recommended_indexes.sql")
    statements = [
        stmt.strip()
        for stmt in sql_path.read_text(encoding="utf-8").split(";")
        if stmt.strip() and not all(l.strip().startswith("--") or not l.strip() for l in stmt.splitlines())
    ]

    import psycopg
    from django.conf import settings
    cfg = settings.DATABASES["default"]
    with psycopg.connect(
        host=cfg["HOST"],
        port=cfg["PORT"],
        user=cfg["USER"],
        password=cfg["PASSWORD"],
        dbname="rl_bench",
        autocommit=True,
    ) as conn:
        with conn.cursor() as cur:
            for stmt in statements:
                t0 = time.time()
                cur.execute(stmt)
                name = stmt.splitlines()[0][:65]
                print(f"  OK ({(time.time()-t0)*1000:.0f} ms): {name}")

            # Try pg_trgm optional extension
            try:
                cur.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
                cur.execute("CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_name_trgm ON core_datasource USING gin (name gin_trgm_ops)")
                cur.execute("CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_code_trgm ON core_datasource USING gin (code gin_trgm_ops)")
                cur.execute("CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_desc_trgm ON core_datasource USING gin (description gin_trgm_ops)")
                print("  OK: pg_trgm extension + GIN trigram indexes enabled!")
            except Exception as e:
                print(f"  SKIP pg_trgm (sin privilegio superuser en DB): {e}")

            cur.execute("ANALYZE")
            print("  OK: ANALYZE completado.")

    print("\n=== EXPLAIN ANALYZE DESPUES DE INDICES ===")
    explain_qs("fields_page_50_after", q_fields)
    explain_qs("search_icontains_after", q_search)


if __name__ == "__main__":
    main()
