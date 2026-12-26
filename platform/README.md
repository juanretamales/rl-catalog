# RL Catalog (`platform`)

Aplicación **Django 6 + DRF + Bootstrap 5.3** que implementa el plano de control de **RL Catalog** (anteriormente *RL Catalog*): catálogo institucional de datos e IA, linaje interactivo, versionado semántico de esquemas, gobernanza, calidad de datos y observabilidad operativa.

---

## Estructura de Aplicaciones

```text
platform/
├── accounts/     # Autenticación unificada (auth_base.html), perfil y recuperación de clave
├── api/          # API REST (DRF + JWT/Knox) y contrato OpenAPI 3.0 (docs/openapi.yaml)
├── config/       # Settings, URLs globales, ASGI/WSGI
├── core/         # Modelos de dominio (1 archivo por modelo), handlers, servicios y plugins
├── panel/        # Panel administrativo (CRUD, Conflictos 3-way, Time-Machine, Calidad, Observabilidad)
├── portal/       # Site de descubrimiento, Design System CSS (base/variables.css) y tests visuales
└── servicedesk/  # Módulo opcional de solicitudes de acceso (FEATURE_SERVICEDESK_ENABLED)
```

---

## Capacidades Destacadas

* **Sistema de Diseño Canónico (`docs/design/design_system.md`):** Fuente única de tokens institucionales en `portal/static/portal/css/base/variables.css` con paridad Light/Dark y validación automática en `portal/tests/test_design_system_lint.py`.
* **Schema Versioning & Time Machine:** `SchemaReconciliationService` (`core/services/schema/`), `DataSourceStructureSnapshot`, `SchemaConflict`, endpoint `POST /api/probes/schema-sync/` y UI en `/panel/conflicts/` y `/panel/structures/<id>/history/`.
* **Enrollment Ed25519 de Probes:** `ProbeEnrollmentToken` (hash SHA-256 de 1 uso) y endpoints `/api/probes/enroll/`, `/rotate-key/`, `/keyring/`.
* **Catálogo e IA:** Taxonomías `ai_model`, `ai_volume`, `vector_store`, `feature_store`, `mcp_server`, roles *Human Oversight*, **Model Card** y seed `manage.py seed_ai_governance`.
* **Observabilidad y Data Quality:** `DataSourceHealthMetric` (`/panel/observability/`) y `DataQualityMetric` (`/panel/quality/`).
* **Arquitectura de Plugins:** `PluginRegistry` (`RL_PLUGINS`, `MenuRegistry`, `TabRegistry`, `ApiRegistry`) en `core/plugins/`.

---

## Comandos Frecuentes

```powershell
# Validar proyecto y OpenAPI
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py spectacular --validate --fail-on-warn --file docs\openapi.yaml

# Ejecutar suite completa aislada (SQLite :memory:)
.\.venv\Scripts\python.exe scripts\run_all_tests.py

# Tareas operativas programables
.\.venv\Scripts\python.exe manage.py seed_ai_governance
.\.venv\Scripts\python.exe manage.py expire_permissions
.\.venv\Scripts\python.exe manage.py sync_probe_health
```

---

## Documentación Relacionada

* **Roadmap oficial:** [docs/roadmap.md](docs/roadmap.md)
* **Sistema de Diseño:** [docs/design/design_system.md](docs/design/design_system.md)
* **Contrato OpenAPI:** [docs/openapi.yaml](docs/openapi.yaml)
* **Benchmark API e Índices PostgreSQL:** [docs/design/api_performance_benchmark_adr.md](docs/design/api_performance_benchmark_adr.md)
* **Licencia:** [../LICENSE.md](../LICENSE.md) (GNU AGPL-3.0)
