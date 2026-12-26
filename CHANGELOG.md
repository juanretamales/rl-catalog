# Changelog — Ecosistema RL Catalog

Todos los cambios relevantes del ecosistema (**`platform`** + **`rl-probe`**) se documentan en este archivo siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y [Versionado Semántico](https://semver.org/lang/es/).

---

## [2.0.0-dev] — En progreso (Observabilidad, Calidad y SPA)

### Añadido
- **Fase 10 — Salud Operativa y Observabilidad:**
  - Modelo `DataSourceHealthMetric` (`uptime_percentage`, `avg_latency_ms`, `is_up`, `freshness_status`: `FRESH` / `STALE` / `UNKNOWN`), sincronización vía `ProbeClient.get_target_metrics` y comando `manage.py sync_probe_health`.
  - API `/api/observability/health/` y dashboard `/panel/observability/`.
  - Exportación externa de auditoría en `rl-probe` (`internal/export/`): **Syslog (RFC 5424)**, **SIEM (HTTP NDJSON)** y **S3-compatible (AWS Signature V4 en stdlib)** + CLI `rl-probe audit export`.
- **Fase 11 — Data Quality & Métricas Operativas:**
  - Modelo `DataQualityMetric` (`null_rate`, `duplicate_count`, `duplicate_rate`, `row_count`, `size_bytes`, `freshness_seconds`, `quality_score`, `status`: `PASS` / `WARN` / `FAIL`) asociado a `DataSource`, `DataSourceStructure`, `DataSourceField` y `Artifact`.
  - Servicio `ingest_connector_statistics`, API `/api/quality/metrics/` y dashboard `/panel/quality/`.
- **Seguridad Determinista Local (`rl-security-gate`):**
  - Integración de **OWASP ZAP** (`zap-baseline.py` + `zap-api-scan.py`) en `docker-compose.strix.yml --profile zap`.
  - Corrección de saneamiento de bytes NUL (`%00`) en `/api/search/` + test de regresión.
- **Rendimiento y Sistema de Diseño:**
  - Eliminación de query N+1 en `/star-map/` (`130 → 10` SQL queries, `~2×` más rápido).
  - Blueprints de Autenticación (`accounts/auth_base.html`), Grafos VueFlow y Estado (`404.html`), además de ampliación de `test_design_system_lint.py` (A11y + Dark Mode).

---

## [1.1.0] — Cierre Técnico Completado

### Añadido
- **Fase 6 y 6.5 — Benchmark API e Índices PostgreSQL:**
  - ADR formal en `platform/docs/design/api_performance_benchmark_adr.md` y script de índices `CONCURRENTLY` + `pg_trgm` GIN.
- **Fase 7 — Dominio Extensible y Certificación de Conectores:**
  - Capa abstracta intermedia `DatabaseDataSourceHandler` en `core/datasource_handlers/`.
  - Certificación de los 6 conectores en `rl-probe` (`postgresql`, `mysql`, `oracle`, `sqlserver`, `mongodb`, `openapi`) contra los 6 pilares (`effectiveScope`, volumetría sin `COUNT(*)`, linaje de vistas/FK, timeouts).
  - **Enrollment y Rotación Automática (Ed25519):** `ProbeEnrollmentToken`, endpoints `/api/probes/enroll/`, `/rotate-key/`, `/keyring/` y CLI `rl-probe enroll` / `rotate`.
  - **Schema Versioning & Time Machine:** `DataSourceStructureSnapshot`, `SchemaConflict`, `SchemaReconciliationService` (SemVer no destructivo), `POST /api/probes/schema-sync/`, centro de resolución `/panel/conflicts/` e historial `/panel/structures/<id>/history/`.
- **Fase 8 — Gobernanza Avanzada y Plugins:**
  - Comités DAMA (`GovernanceGroup` / `GovernanceGroupMember`), expiración automática de permisos (`manage.py expire_permissions`) y `PluginRegistry` (`RL_PLUGINS`, `MenuRegistry`, `TabRegistry`, `ApiRegistry`).
- **Fase 8.5 — Catálogo y Gobernanza de IA:**
  - Nuevos tipos (`ai_model`, `ai_volume`, `vector_store`, `feature_store`, `mcp_server`), `ArtifactType` (`ML_TRAINING`, `RAG_PIPELINE`, `AI_AGENT`, `INFERENCE`), taxonomías (Proveedor, Modalidad Local/Nube/Híbrido, Riesgo EU AI Act), plantilla **Model Card** y conectores Read-Only en Go (`ollama` / `openai_compat`, `mlflow`, `mcp`, `pgvector`).
- **Fase 9 — Cierre Técnico `v1.1`:**
  - Exportación oficial `platform/docs/openapi.yaml` (`0` errores / `0` warnings) y suite completa (`333 passed` en `platform`, `19` paquetes Go en verde en `rl-probe`).

---

## [1.0.0] — Release Base Estable

### Añadido
- **Fases 0–5:** Dominio completo (`DataSource`, `Structure`, `Field`, `Relation`, `Artifact`, `Organization`, `DataDomain`, `Glossary`, `Classification`, `VisibilityLevel` `IOR`/`RSI`/`RES`, `PermissionGrant`, `AccessEvent`), separación `Site` (lectura) vs `Panel` (CRUD), `servicedesk` opcional por feature flag, `accounts`, Sistema de Diseño Canónico (`variables.css` Light/Dark), 288 snapshots visuales y `rl-probe` Read-Only con HMAC-SHA256 y auditoría encadenada.
