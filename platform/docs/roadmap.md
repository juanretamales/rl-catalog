# Roadmap Oficial — Ecosistema RL Catalog

> **Fuente única de verdad del roadmap.** Reconcilia la evolución de **`platform`** (Django + DRF + UI Django nativa) y **`rl-probe`** (Go, repositorio independiente `../rl-probe`), así como el futuro repositorio SPA **`rl-web`**.

## Visión

RL Catalog es una plataforma de catálogo y gobernanza de datos centrada en el activo (`DataSource`), diseñada para descubrir, documentar, clasificar, gobernar y auditar activos de datos con arquitectura modular y desacoplada.

---

## Reglas de Evolución del Roadmap

Estas reglas tienen prioridad sobre cualquier fase específica:

1. **No agregar modelos nuevos al dominio (`core/models`) antes de cerrar V1** (salvo corrección de bugs del dominio V1 o decisión arquitectónica formal).
2. **Estabilizar antes de expandir:** no abrir nuevas funcionalidades de `v1.1`/`v2.0` ni un 3er repositorio (`rl-web`) mientras no esté completada la **Fase 5 — Nivelación y Cierre de V1** (Design System canónico + cobertura de pruebas UI/API/Go/Contratos).
3. **Todo modelo o módulo nuevo debe justificar su versión** (`v1.0`, `v1.1` o `v2.0`) y su relación con `DataSource`.
4. **El dominio (`core`) tiene prioridad sobre la UI**, y no se crean tablas por tecnología (se especializa vía `DataSource` → `DataSourceType` → `DataSourceClass` / `Handler`).
5. **`servicedesk` permanece desacoplado** como plugin opcional controlado por feature flag.
6. **Release Security Gate obligatorio (Strix):** cada nueva **versión estable (Release: `v1.0`, `v2.0`, `v3.0`)** debe superar una auditoría de pentesting autónomo con **Strix** en entorno Docker efímero antes de publicarse. No se ejecuta en desarrollo diario.
7. **Experimentación y Benchmarks aislados:** los prototipos de rendimiento o arquitectura (ej. benchmark `DRF` vs `FastAPI+Django` vs `django-bolt`) se ejecutan exclusivamente en **ramas especiales e independientes**, sin incorporar dependencias permanentes al tronco principal hasta aprobar su ADR.
8. **Política de Versionado Beta (`0.2.X` → `v1.0.0`):** todo el desarrollo previo al cierre completo de conectores y comparativa de robustez frente a otros catálogos permanece en **BETA** bajo tags `0.2.X` (donde `X` corresponde a cada hito/commit importante en `master`). El lanzamiento oficial **`v1.0.0`** se reserva para cuando se complete todo el roadmap (`platform`, `rl-probe`, conectores, Site y `rl-web`) y se valide la paridad frente a otros catálogos.

---

## Arquitectura del Ecosistema por Repositorios

| Repositorio | Stack | Estado | Frontera / Contrato |
| :--- | :--- | :--- | :--- |
| **`platform`** | Python / Django 6 / DRF / Templates (`panel` + `site`) | **Activo (`v1.0` / `v1.1`)** | Expone OpenAPI (`/api/schema/`) y consume Probes vía HMAC-SHA256 |
| **`rl-probe`** | Go (servicio independiente Read-Only) | **Activo (`v1.0` / `v1.1`)** | API declarativa `/v1/*` + HMAC-SHA256 + Policy local + Audit Archive |
| **`rl-web`** *(futuro)* | Vue 3 / Vite / TypeScript (SPA independiente) | **Planificado (Post-V1 / Fase 9)** | Consume exclusivamente `openapi.yaml` versionado de `platform` |

---

# Versión 1 — Catálogo de Datos Gobernado (Estable)

> **Objetivo:** Operar un catálogo de datos institucional completo, seguro, visualmente consistente y protegido por una red de pruebas automatizadas que permita escalar el desarrollo asistido por IA.

## Fase 0 — Inventario y Fundaciones del Dominio *(Completada)*
- [x] Modelo de dominio central (`DataSource`, `DataSourceType`, `Organization`, `DataDomain`, `Glossary`, `Classification`, `Tag`, `Licence`, `VisibilityLevel`, `Artifact`, `Structure`, `Field`).
- [x] Gobernanza, contribuciones, permisos y auditoría (`GovernanceRole`, `ResponsibilityAssignment`, `PermissionGrant`, `PermissionEvent`, `AccessEvent`).
- [x] Separación de apps Django (`core`, `accounts`, `api`, `panel`, `portal` legacy, `servicedesk` opcional).

## Fase 1 — Experiencia Web Base (`Site`) *(Completada)*
- [x] Navegación, Home, Exploración de DataSources, Dominios, Organizaciones, Glosarios, Roles, Responsables, Clasificaciones, Licencias, Etiquetas y Visibilidad.
- [x] Separación funcional Site (lectura/descubrimiento) vs. Panel (operación/CRUD).

## Fase 2 — Panel Operativo y Desacoplamiento *(Completada en lógica; limpieza pendiente en Fase 5)*
- [x] CRUD operativo en `panel/` (DataSources, Dominios, Organizaciones, Tipos, Visibilidad, Glosarios, Licencias, Etiquetas, Clasificaciones, Roles, Usuarios, Artifacts, Attachments, ProbeNodes).
- [x] Migración de vistas administrativas desde `portal` hacia `panel/views/` y `panel/urls.py`.
- [x] `accounts` independiente (`/perfil/`, login técnico fallback).
- [x] `servicedesk` desacoplado bajo `FEATURE_SERVICEDESK_ENABLED` (`SERVICEDESK_LAYOUT_MODE = "integrated"`).

## Fase 3 — Gobernanza, Seguridad y Auditoría *(Completada)*
- [x] `VisibilityLevel` centralizado en `core` y aplicado en Site, Panel y API (`IOR`, `RSI`, `RES`).
- [x] `ResponsibilityAssignment` y `PermissionGrant` (conceder/revocar) en Panel y API.
- [x] Registro automático de `AccessEvent` y `PermissionEvent`.

## Fase 4 — Relaciones, Linaje Manual y Clasificación *(Completada)*
- [x] Linaje manual (`DataSourceRelation` y `Artifact`) + vista global de linaje.
- [x] Clasificaciones (`Classification` / `ClassificationOption`) aplicadas a `DataSource` y `DataSourceField`.

## Fase 5 — Nivelación, Calidad y Cierre de V1 *(Completada — Release `v1.0`)*
> Plan operativo detallado en [`plans/ecosystem_leveling_plan.md`](../plans/ecosystem_leveling_plan.md).

### 5.1 Gobernanza de Agentes IA y Higiene
- [x] Plugin multi-repo `rl-ecosystem` (subagentes especializados + hooks deterministas anti-Git y `plans/` vs `docs/`).
- [x] Unificación de roadmap oficial y corrección de reglas desalineadas.

### 5.2 Sistema de Diseño Canónico (`rl-design-system`)
- [x] Catálogo vivo de tokens reales (`docs/design/design_system.md`: `--color-*`, `[data-theme="dark"]`) y componentes CSS (`components/*.css`, `layout/*.css`).
- [x] 4 **Golden Blueprints HTML** (Listado, Detalle, Formulario Panel, Confirmación) para Site y Panel.
- [x] Alinear `rl-ux-consistency-reviewer` y `rl-design-system` con el CSS real + corrección de quiebre responsivo `.app-sidebar` + check automatizado (`portal/tests/test_design_system_lint.py`).
- [x] Limpieza de archivos legacy (`theme copy*.css`, PNGs pre-renombrado, 53 `.bak_migrate` y stub `portal/views/panel/`) respaldados en `tmp/legacy_backup_20261208/` (`tmp/` en `.gitignore`).

### 5.3 Red de Seguridad de Pruebas (`platform` + `rl-probe`) *(Completada)*
- [x] Runner único aislado `scripts/run_all_tests.py` (100% de apps sin filtros — **`253 passed, 0 failed, 0 xfailed`**).
- [x] Contrato OpenAPI (`drf-spectacular --validate --fail-on-warn`) en **0 errores y 0 warnings**, protegido por `api/tests/test_openapi_schema.py`.
- [x] Cobertura funcional UI cerrada en Panel, Accounts, Site y ServiceDesk:
  - Panel: `home_views`, `user_views`, `probenode_views`, `datasource_probe_user_views`, `role_views`, `artifact_views`, `panel_lineage_view` y `attachments` (migración completa al modelo versionado `*Attachment` + `*AttachmentVersion`, remediación de controles de acceso `can_access_panel` y bug 500 en búsqueda de artefactos).
  - Accounts: login técnico, perfil, edición (feature flag), cambio y recuperación de contraseña.
  - Site: `global_search` (con visibilidad), `artifacts_view`, `artifact_detail_view`, `datasource_governance_view`, `datasource_permissions_view`, `lineage_global`, `site_concepts` y descargas friendly de adjuntos.
  - ServiceDesk: flujo completo solicitud/aprobación/rechazo + remediación atómica de `approve_access_request` (`subject_user`).
- [x] Blindaje de `ProbeClient` en `platform` (validación `date`/`target`, ruteo `POST /v1/users`, `extract_probe_users` unificado en `api` y `panel`).
- [x] Línea base visual completa congelada (**96/96 pantallas × Light, Dark y Mobile = 288/288 capturas**, `0.00% diff` verificado con `compare_visual_snapshots.py`).
- [x] Nivelación y endurecimiento de `rl-probe` (Go): `internal/api/*` + `internal/observability/*` + remediación de los 8 hallazgos QA (incluyendo `fail_closed`, `RWMutex`, `?date=`, `DisallowUnknownFields`, `ProbeError` JSON, `405` y envelope canónico §16) + actualización de `PLANNING.md` §22 → `go vet ./...` PASS y **`121 PASS, 0 SKIP, 0 FAIL`**.

### 5.4 Release Gate `v1.0` — Auditoría de Seguridad con Strix *(Cerrada para `v1.0`)*
> Acta oficial en [`docs/audits/security/release_v1.0_strix_audit.md`](audits/security/release_v1.0_strix_audit.md).
- [x] Pre-flight técnico `v1.0` completado (`253 passed`, OpenAPI `0` warnings, `288/288` snapshots, Go tests PASS, integración E2E en vivo contra los 5 motores y `manage.py check --deploy` auditado).
- [x] Stack efímero `docker-compose.strix.yml` validado y corrida exploratoria Strix ejecutada (threat model + `0` hallazgos antes de topar límites externos de capa gratuita LLM; corrida profunda diferida para cuando haya cuota dedicada).
- [x] Congelamiento del dominio V1 y autorización de **Release `v1.0`** (el usuario gestiona `git tag v1.0`).

---

# Versión 1.1 (`v1.1`) — Integración, Metadata Automática y Escalabilidad

> **Objetivo:** Sobre la misma base estable de `v1.0` (sin breaking changes), automatizar descubrimiento de metadatos con conectores certificados, simplificar vinculación de Probes, optimizar rendimiento de API con evidencia real y expandir gobernanza organizacional.

## Fase 6 — Benchmark de Rendimiento API a Nivel de Aplicación *(Completada en `develop/api-performance`)*
> **Regla:** Ejecutar en ramas independientes dedicadas para no contaminar el tronco principal ni agregar dependencias sin ADR aprobado.
- [x] Dataset sintético pesado en PostgreSQL (`500` DataSources, `10,000` estructuras, `250,000` `DataSourceField`, permisos y visibilidad realistas en BD dedicada `rl_bench`).
- [x] Benchmark comparativo a nivel de aplicación sobre los 6 flujos críticos (`datasources`, `structures`, `fields`, `search`, `lineage`):
  - [x] Escenario A: `Django + DRF` (baseline actual).
  - [x] Escenario B: `Django + DRF optimizado` (paginación global DRF, `Exists` en visibilidad, `select_related`, `order_by('pk')`).
  - [x] Escenario C: `FastAPI + integración Django ORM`.
  - [x] Escenario D: `django-bolt` (Rust Actix-Web + PyO3 + `msgspec`).
- [x] ADR formal ([`docs/design/api_performance_benchmark_adr.md`](design/api_performance_benchmark_adr.md)) con métricas `p50`/`p95`, `req/s` y SQL queries/request.

## Fase 6.5 — Índices y Optimización en Base de Datos (`PostgreSQL`) *(Completada en `develop/api-performance`)*
- [x] Perfilado con `EXPLAIN (ANALYZE, BUFFERS)` sobre `250,000` filas (`Execution Time` de `fields` bajó `1.003 ms` → `0.424 ms`, `Planning Time` `10.3 ms` → `2.8 ms`).
- [x] Diseño y validación de script SQL (`CREATE INDEX CONCURRENTLY`) + `pg_trgm` GIN en [`scripts/bench/phase6_5_recommended_indexes.sql`](../scripts/bench/phase6_5_recommended_indexes.sql).

## Fase 7 — Dominio Extensible y Certificación de Conectores (`rl-probe`)
- [x] Base `DataSourceHandler` / `DataSourceClass` y registry en `core`.
- [x] Arquitectura segura de `rl-probe` (Go): HMAC-SHA256, política local, auditoría encadenada y conectores iniciales implementados (`postgresql`, `oracle`, `sqlserver`, `mysql`, `mongodb`).
- [x] Refactor de capa abstracta intermedia (`DatabaseDataSourceHandler`) en `core`.
- [x] Certificación de cada conector contra los 6 pilares de `probe-connector-standards` (volumetría sin `COUNT(*)`, linaje de vistas, paginación/streaming, preservación de gobernanza).
- [x] **Enrollment y Rotación Automática de Probes (`rl-probe enroll` / `rotate`):** Fase A (Ed25519 + token efímero de un solo uso `ACTIVE` → `GRACE` → `REVOKED`) implementada en `platform` y `rl-probe` (Fase B mTLS X.509 pendiente para Enterprise; ver `plans/probe_enrollment_and_key_rotation_plan.md`).
- [x] Schema Versioning & Time Machine (reconciliación no destructiva con SemVer, ver `plans/schema_versioning_and_timemachine_plan.md`).
- [x] Conector API / OpenAPI (`openapi` en `rl-probe` + `ENDPOINT`/`RESOURCE` en `platform`; verificado en vivo con `petstore-openapi` en `rl_catalog_db`).

## Fase 8 — Gobernanza Avanzada y Arquitectura de Plugins
- [x] `GovernanceGroup` / `GovernanceGroupMember` y comités DAMA.
- [x] Flujos avanzados de aprobación y expiración automática de permisos.
- [x] Evaluación e implementación controlada de `PluginRegistry` (`RL_PLUGINS`, `MenuRegistry`, `TabRegistry`, `ApiRegistry`).

## Fase 8.5 — Catálogo y Gobernanza de Inteligencia Artificial (Unity Catalog + EU AI Act / NIST / ISO 42001)
> Plan detallado en [`plans/ai_catalog_and_governance_plan.md`](../plans/ai_catalog_and_governance_plan.md).
- [x] Nuevos `DataSourceType` (`ai_model`, `ai_volume`, `vector_store`, `feature_store`, `mcp_server`) y `ArtifactType` (`ML_TRAINING`, `RAG_PIPELINE`, `AI_AGENT`, `INFERENCE`).
- [x] Clasificaciones de **Proveedor de IA**, **Modalidad de Despliegue (`Local` vs `Nube` vs `Híbrido`)**, **Nivel de Riesgo (EU AI Act)**, roles de *Human Oversight* y plantilla de **Model Card**.
- [x] Conectores Read-Only de IA en `rl-probe` (`mlflow`, `ollama`/`openai_compat`, `mcp`, extensión `pgvector`) + visualización en **Mapa Estelar**.

## Fase 9 — Cierre de `v1.1` y Release Gate `v1.1`
- [x] Paridad API completa verificada + exportación oficial de `openapi.yaml` `v1.1` (`docs/openapi.yaml`, `0` errores / `0` warnings).
- [x] Pruebas completas (`333 passed` en `platform` + `19` paquetes Go en verde en `rl-probe`), hardening (`manage.py check --deploy` auditado) y documentación actualizada.
- [ ] **Release Security Gate (Strix)** en Docker efímero para **Release `v1.1`** *(diferido temporalmente hasta configurar un proveedor LLM con soporte de `tool calling` en `.env.strix`)*.

---

# Versión 2 (`v2.0`) — Observabilidad, Calidad de Datos y Front SPA Independiente (`rl-web`)

> **Objetivo:** Incorporar observabilidad operativa, data quality y una experiencia SPA escalable en repositorio independiente.

## Fase 10 — Salud Operativa y Observabilidad
- [x] Base inicial de polling/storage de salud en `rl-probe` (`internal/observability/`).
- [x] Integración de salud operativa, disponibilidad, frescura y métricas históricas en `platform`.
- [x] Exportación de auditoría de `rl-probe` hacia destinos externos (S3/SIEM/syslog).

## Fase 11 — Data Quality & Métricas Operativas
- [x] Modelo de calidad de datos (`null rate`, duplicados, freshness, volumetría histórica) asociado a `DataSource` / `Structure` / `Field`.
- [x] Integración con `Artifact` y conectores.

## Fase 12 — Front SPA Independiente (`rl-web`, Repo #3)
- [ ] Crear repositorio independiente `rl-web` (Vue 3 + Vite + TypeScript) generando tipos y cliente desde `openapi.yaml` oficial de `platform`.
- [ ] Vistas ricas: linaje interactivo (Vue Flow), dashboards de gobernanza/accesos y búsqueda facetada.
- [ ] Mantener UI Django nativa como modo ligero/administrativo opcional.

## Fase 13 — Cierre de `v2.0` y Release Gate `v2.0`
- [ ] Suite E2E completa + rendimiento + documentación.
- [ ] **Release Security Gate (Strix)** en Docker efímero para **Release `v3.0`**.

---

# Backlog de Expansión de Conectores (`rl-probe` + `platform`)

> **Referencia arquitectónica:** Catálogo de integraciones inspirado en OpenMetadata `v2.1.x` (`docs.open-metadata.org/v2.1.x/connectors`), adaptado al principio **Zero-Trust / Read-Only** de `rl-probe` (Go) y mapeado en `platform` mediante `DataSource` + `DataSourceType` + `Artifact` sin crear tablas por tecnología.

| Categoría | Implementados en `rl-probe` / `platform` | Backlog de Expansión (Referencia OpenMetadata) |
| :--- | :--- | :--- |
| **Database (SQL / Warehouses / NoSQL / Vector)** | `postgresql`, `mysql`, `oracle`, `sqlserver`, `mongodb`, `pgvector`, `declarative_sql` | `Snowflake`, `Google BigQuery`, `Amazon Redshift` / `Redshift Serverless`, `Databricks` (`Unity Catalog`), `Delta Lake`, `Apache Iceberg`, `Amazon Athena`, `ClickHouse`, `CockroachDB`, `Couchbase`, `DynamoDB`, `Cassandra`, `Greenplum`, `Apache Hive`, `IBM Db2`, `Apache Impala`, `Azure SQL`, `Databend`, `Doris`, `Druid`, `Exasol`, `Qdrant` / `Milvus` / `Pinecone` |
| **API & Agentes (MCP)** | `openapi`, `mcp` | `GraphQL`, `gRPC / Protobuf`, `REST Catalogs` |
| **Pipeline / Orquestación / ELT** | Modelado vía `Artifact` en `platform` | `Apache Airflow` (+ `OpenLineage`), `Dagster`, `Prefect`, `dbt` / `dbt Cloud`, `Airbyte`, `Fivetran`, `Apache Flink`, `AWS Glue`, `Apache NiFi`, `Databricks Pipeline`, `Domo Pipeline`, `KafkaConnect` |
| **Dashboard / BI** | — | `Tableau`, `Power BI`, `Looker`, `Apache Superset`, `Grafana`, `Lightdash`, `Metabase`, `Mode`, `Domo` |
| **Messaging / Streaming** | — | `Apache Kafka`, `KafkaConnect`, `Amazon Kinesis`, `Google Cloud Pub/Sub`, `Redpanda`, `NATS JetStream` |
| **ML Model / IA** | `mlflow`, `ollama`, `openai_compat` | `Amazon SageMaker`, `Google Vertex AI`, `Hugging Face Hub` |
| **Storage / Data Lakes / Drive** | — | `Amazon S3` (`AWS S3 Data Lake`), `Google Cloud Storage (GCS)`, `Azure ADLS Gen2`, `Google Drive`, `MinIO` |
| **Search, Metadata & Otros** | — | `Elasticsearch` / `OpenSearch`, `LDAP`, `Apache Atlas`, `Amundsen`, `Alation` |
