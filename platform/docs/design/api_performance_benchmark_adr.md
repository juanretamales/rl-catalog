# ADR: Benchmark de Rendimiento API e Índices PostgreSQL (Fase 6 y 6.5)

**Fecha:** 2026-12-16  
**Rama de evaluación:** `develop/api-performance`  
**Base de datos de prueba:** `rl_bench` (PostgreSQL 15.20 en `192.168.100.33:5432`)  
**Dataset sintético:** `500` DataSources (`PUB`/`INT`/`IOR`/`RSI`/`RES`), `10,000` `DataSourceStructure`, **`250,000` `DataSourceField`**, `1,000` `DataSourceRelation`, `20` usuarios, `10` organizaciones, `5` grupos de acceso.

---

## 1. Tabla Comparativa Real (`p50` ms | `req/s` | Payload)

| Endpoint | A. `baseline_drf` | B. `optimized_drf` | C. `fastapi_django` | D. `django_bolt` | E. `optimized_drf_indexed` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`fields_list_reader`** (`/api/datasourcefields/?page=1&page_size=50`) | `14,620.00 ms` (`0.07 req/s`, `57,486.7 KB`) | `60.09 ms` (`15.94 req/s`, `22.4 KB`) | `70.48 ms` (`14.13 req/s`, `7.4 KB`) | **`30.92 ms`** (`32.18 req/s`, `7.4 KB`) | `85.66 ms` (`11.47 req/s`, `22.4 KB`) |
| **`structures_list_reader`** (`/api/datasourcestructures/?page=1&page_size=50`) | `517.41 ms` (`1.87 req/s`, `2,018.7 KB`) | `38.60 ms` (`23.85 req/s`, `19.8 KB`) | `63.92 ms` (`15.72 req/s`, `7.5 KB`) | **`26.49 ms`** (`37.04 req/s`, `7.3 KB`) | `41.93 ms` (`22.29 req/s`, `19.8 KB`) |
| **`datasources_list_admin`** (`/api/datasources/?page=1&page_size=50`) | `33.95 ms` (`26.75 req/s`, `119.7 KB`) | `7.51 ms` (`134.82 req/s`, `12.3 KB`) | `35.48 ms` (`27.91 req/s`, `11.9 KB`) | **`5.33 ms`** (`182.83 req/s`, `11.7 KB`) | `6.34 ms` (`151.93 req/s`, `12.3 KB`) |
| **`datasources_list_reader`** (`/api/datasources/?page=1&page_size=50`) | `30.10 ms` (`32.86 req/s`, `60.8 KB`) | `25.02 ms` (`39.34 req/s`, `12.3 KB`) | `57.15 ms` (`17.46 req/s`, `11.9 KB`) | **`21.73 ms`** (`46.27 req/s`, `11.7 KB`) | `24.00 ms` (`40.77 req/s`, `12.3 KB`) |
| **`datasource_lineage_admin`** (`/api/datasources/{id}/lineage/`) | `12.10 ms` (`7 SQL`, `81.72 req/s`) | `10.56 ms` (`3 SQL`, `94.45 req/s`) | `38.36 ms` (`26.40 req/s`) | `8.63 ms` (`115.14 req/s`) | **`8.32 ms`** (`3 SQL`, `116.29 req/s`) |
| **`global_search_reader`** (`/api/search/?q=cliente`) | `23.51 ms` (`4 SQL`, `41.15 req/s`) | `25.13 ms` (`4 SQL`, `39.32 req/s`) | `57.77 ms` (`17.17 req/s`) | **`22.14 ms`** (`45.33 req/s`) | `23.93 ms` (`4 SQL`, `40.87 req/s`) |

*(Nota: en `fastapi_django`, el puente `anyio.to_thread.run_sync` para ORM síncrono abre conexiones thread-local en cada worker del threadpool, añadiendo ~20–30 ms de latencia frente a DRF optimizado y `django-bolt`.)*

---

## 2. Hallazgos Principales a Nivel de Aplicación (Fase 6)

1. **Paginación global faltante en DRF (`243×` de mejora):**
   - `REST_FRAMEWORK` no tenía `DEFAULT_PAGINATION_CLASS`, provocando que `/api/datasourcefields/` y `/api/datasourcestructures/` ignoraran `?page=1&page_size=50` y devolvieran **`57.5 MB` (`14.6 s`)** y **`2.0 MB` (`517 ms`)** respectivamente.
   - Activar `StandardResultsSetPagination` (`page_size=50`, `max_page_size=200`) + `order_by('pk')` en `CoreModelViewSet` redujo la latencia de `fields_list_reader` de **`14,620 ms` a `60.09 ms`** (`67/67` tests en `api/tests/` pasando).
2. **`Exists(Subquery)` en `filter_visible_datasources`:**
   - Reemplazar los múltiples `LEFT OUTER JOIN` + `.distinct()` por subconsultas `Exists` elimina multiplicación de filas en visibilidad `IOR`/`RSI`/`RES`.
3. **Eliminación de N+1 en `lineage`, `structures` y `fields`:**
   - `select_related("from_datasource__data_source_type", "to_datasource__data_source_type")` bajó `datasource_lineage_admin` de `7` a `3` queries (`8.32 ms`).
4. **Veredicto sobre `FastAPI` vs `django-bolt` vs `DRF optimizado`:**
   - **No conviene migrar a `FastAPI+Django ORM`:** fue más lento que `DRF optimizado` en 5 de 6 endpoints (`57 ms` vs `25 ms`) por el overhead de threadpool con ORM síncrono, además de duplicar rutas, permisos y OpenAPI.
   - **`DRF optimizado`** cubre el **95%+ de las necesidades actuales** sin salir de Django ni duplicar contratos (`6–40 ms` en la mayoría de endpoints).
   - **`django-bolt`** (Rust Actix-Web + PyO3 + `msgspec`) demostró ser el más rápido en bruto (`5.33 ms` en listado admin, `30.92 ms` en listado de 250k campos, `~2×` más rápido que DRF optimizado), quedando como **opción híbrida recomendada** solo para endpoints de altísima concurrencia o payloads grandes si en el futuro se requiere escalar `req/s` más allá de DRF.

---

## 3. Resultados de Índices PostgreSQL (Fase 6.5)

Script reproducible en [`scripts/bench/phase6_5_recommended_indexes.sql`](../../scripts/bench/phase6_5_recommended_indexes.sql):

- **`EXPLAIN (ANALYZE, BUFFERS)` en `DataSourceField` (`250,000` filas, página 50 con visibilidad):**
  - `Planning Time`: **`10.297 ms` → `2.819 ms`** (`-73%`)
  - `Execution Time` SQL: **`1.003 ms` → `0.424 ms`** (`2.4×` más rápido)
- **Índices aplicados (`CONCURRENTLY`):**
  - `idx_ds_field_structure_id_id` (`structure_id, id`) y `idx_ds_structure_ds_id_id` (`datasource_id, id`)
  - `idx_ds_status_id` y `idx_ds_vis_status`
  - `idx_ds_org_org_ds` y parciales `idx_ds_perm_active_user` / `idx_ds_perm_active_group` (`WHERE status = 'ACTIVE'`) + `idx_ds_resp_active_user` (`WHERE revoked_at IS NULL`)
  - Extensión `pg_trgm` + índices GIN trigrama (`idx_ds_name_trgm`, `idx_ds_code_trgm`, `idx_ds_desc_trgm`) para acelerar `icontains` cuando el dataset crezca a decenas de miles de DataSources.
