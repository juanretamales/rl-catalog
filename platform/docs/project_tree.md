# Árbol del Proyecto RL Catalog (`docs/project_tree.md`)

Este documento provee una referencia rápida de la estructura del repositorio de RL Catalog, detallando el propósito funcional de cada módulo y archivo para facilitar la navegación y el mantenimiento.

---

## 1. Árbol General de Directorios

```text
platform/
├── accounts/                      # Identidad, perfiles de usuario y autenticación técnica
│   ├── models/                    # Modelos de usuario y perfil
│   ├── views/                     # Vistas de autenticación y perfil
│   └── urls.py                    # Rutas de autenticación (/accounts/, /perfil/)
├── api/                           # Capa REST para integración externa (DRF)
│   ├── permissions/               # Permisos de acceso a la API REST
│   ├── serializers/               # Serializers DRF para entrada y salida de datos
│   ├── viewsets/                  # ViewSets REST para CRUD y endpoints operativos
│   └── urls.py                    # Enrutador REST principal (DefaultRouter)
├── config/                        # Configuración global de la aplicación Django
│   ├── asgi.py                    # Punto de entrada ASGI
│   ├── wsgi.py                    # Punto de entrada WSGI
│   ├── settings.py                # Configuración global, apps instaladas, DB y middlewares
│   └── urls.py                    # Enrutamiento raíz del proyecto
├── core/                          # Dominio central del catálogo institucional de datos
│   ├── forms/                     # Formularios compartidos del dominio
│   ├── migrations/                # Migraciones del esquema de base de datos
│   ├── models/                    # Modelos de negocio (1 archivo por entidad, camelCase)
│   ├── services/                  # Servicios y reglas de negocio reutilizables
│   ├── templates/core/includes/   # Includes visuales transversales (ej. base_head.html)
│   └── utils/                     # Utilidades generales, validadores y formateadores
├── panel/                         # UI de administración operativa del catálogo
│   ├── forms/                     # Formularios administrativos
│   ├── views/                     # Vistas operativas de creación y edición
│   └── urls.py                    # Enrutamiento de administración (/panel/)
├── portal/                        # UI pública de descubrimiento y navegación (legacy en migración)
│   ├── static/                    # Archivos estáticos compartidos (CSS, JS)
│   ├── templates/                 # Templates HTML del catálogo y panel
│   ├── views/                     # Vistas de exploración y detalle
│   └── urls.py                    # Rutas públicas del catálogo
├── servicedesk/                   # Módulo opcional de tickets y solicitudes de acceso
├── docs/                          # Documentación técnica oficial del proyecto
│   ├── architecture.md            # Arquitectura global y capas del sistema
│   ├── conventions.md             # Convenciones de código, modelos y nomenclatura
│   ├── domain_model.md            # Modelo conceptual y entidades de catálogo
│   ├── project_map.md             # Mapa rápido de ubicación de módulos
│   └── project_tree.md            # Este documento: árbol detallado y propósito funcional
└── manage.py                      # Punto de entrada CLI de Django
```

---

## 2. Descripción Detallada por Componente

### Capa `core` (Dominio Central)
Contiene las entidades maestras, reglas de gobernanza y lógica de catálogo compartida entre `api`, `panel` y `portal`.

#### [`core/models/dataSource.py`](core/models/dataSource.py)
- **Propósito:** Entidad central del catálogo institucional. Representa un activo de datos catalogable (tablas, vistas, archivos, APIs) con su metadata, visibilidad y estado de ciclo de vida.
- **Relaciones (Graphify):** Exportado en [`core/models/__init__.py`](core/models/__init__.py); consumido por [`api/serializers/datasource.py`](api/serializers/datasource.py), [`api/viewsets/datasource.py`](api/viewsets/datasource.py), [`core/forms/dataSourceForm.py`](core/forms/dataSourceForm.py) y vistas de `panel`/`portal`.
- **Dependencias:** Utilidades de contenido en [`core/utils/content_utils.py`](core/utils/content_utils.py).

#### [`core/models/dataSourceAttachment.py`](core/models/dataSourceAttachment.py)
- **Propósito:** Representa una versión concreta de un adjunto documental vinculado a una familia lógica de adjuntos en un DataSource (diccionarios de datos, guías, etc.).
- **Diferencia conceptual:** A diferencia de `artifactAttachment.py`, está ligado al catálogo maestro del DataSource y no a pipelines o artefactos ETL.

#### [`core/models/organization.py`](core/models/organization.py)
- **Propósito:** Representa las unidades o entidades organizacionales dueñas de los datos y dominios.

#### [`core/models/dataDomain.py`](core/models/dataDomain.py)
- **Propósito:** Agrupación temática o funcional de DataSources para gobernanza por dominio.

#### [`core/models/dataSourceStructureSnapshot.py`](core/models/dataSourceStructureSnapshot.py)
- **Propósito:** Almacena capturas periódicas de esquema, volumetría (+Δ filas, +Δ bytes) y SemVer para el Time-Machine de tablas.

#### [`core/models/schemaConflict.py`](core/models/schemaConflict.py)
- **Propósito:** Encola discrepancias de esquema entre la BD y el catálogo para su resolución mediante la interfaz 3-way merge en el Panel.

#### [`core/services/schema/`](core/services/schema/)
- **Propósito:** Motor analítico de diferencias de esquema (`diff_calculator.py`) y servicio de reconciliación no destructiva con preservación de gobernanza (`reconciliation_service.py`).

#### [`core/templates/core/includes/base_head.html`](core/templates/core/includes/base_head.html)
- **Propósito:** Include transversal oficial para el `<head>` HTML común entre aplicaciones.

---

### Capa `api` (REST API - DRF)
Exposición de endpoints para integración con servicios externos, frontends desacoplados o agentes.

#### [`api/urls.py`](api/urls.py)
- **Propósito:** Registro central de rutas REST usando `DefaultRouter` y endpoints específicos.
- **Relaciones (Graphify):** Importa los ViewSets registrados en [`api/viewsets/`](api/viewsets/).

#### [`api/viewsets/datasource.py`](api/viewsets/datasource.py)
- **Propósito:** ViewSet REST para operaciones CRUD y acciones personalizadas sobre DataSources.
- **Relaciones (Graphify):** Consume [`core/models/dataSource.py`](core/models/dataSource.py) y [`api/serializers/datasource.py`](api/serializers/datasource.py); hereda de [`api/viewsets/base.py`](api/viewsets/base.py).

#### [`api/serializers/datasource.py`](api/serializers/datasource.py)
- **Propósito:** Serialización y validación de entrada/salida para la entidad DataSource.

---

### Capa `panel` (Administración Operativa)
Interfaz para administradores, curadores de datos y usuarios operativos que gestionan el catálogo.

#### [`panel/urls.py`](panel/urls.py)
- **Propósito:** Enrutador de pantallas administrativas y operativas de edición de datos.

#### [`panel/views/`](panel/views/)
- **Propósito:** Controladores operativos para creación, edición, linaje y asignación de permisos.

---

### Capa `accounts` (Identidad y Perfiles)
Gestión técnica independiente de usuarios, autenticación y recuperación de credenciales.

#### [`accounts/urls.py`](accounts/urls.py)
- **Propósito:** Rutas técnicas de login, logout, perfil y recuperación de contraseña.

---

### Capa `config` (Configuración Django)
Configuraciones globales del framework.

#### [`config/settings.py`](config/settings.py)
- **Propósito:** Definición de bases de datos, aplicaciones instaladas, middlewares y variables de entorno.

#### [`config/urls.py`](config/urls.py)
- **Propósito:** Enrutador raíz que distribuye tráfico hacia `panel/`, `api/`, `accounts/` y `portal/`.

---

### Capa `api/tests` (Suite de Verificación Aislada de API)
Contiene las pruebas aisladas (SQLite in-memory) para cada endpoint REST (`/api/*`), asegurando que la capa de API sea 100% confiable y ejecutable sin bases de datos externas.

- [`api/tests/base.py`](api/tests/base.py): Mixin común con autenticación de usuarios (regular, staff, admin) y generador dinámico de URLs de routers.
- [`api/tests/test_api_datasource.py`](api/tests/test_api_datasource.py): CRUD, serialización, soft delete y hard delete para `/api/datasources/`.
- [`api/tests/test_api_structure.py`](api/tests/test_api_structure.py): Endpoints `/api/datasourcestructures/` y `/api/datasourcefields/`, validando metadata y comentarios DDL.
- [`api/tests/test_api_organization.py`](api/tests/test_api_organization.py): Endpoints `/api/organizations/` y árbol jerárquico `/api/organizations/tree/`.
- [`api/tests/test_api_datadomain.py`](api/tests/test_api_datadomain.py): Endpoints de dominios de negocio `/api/datadomains/`.
- [`api/tests/test_api_glossary.py`](api/tests/test_api_glossary.py): Endpoints `/api/glossaries/` y `/api/glossaryterms/`.
- [`api/tests/test_api_tag.py`](api/tests/test_api_tag.py): Endpoints `/api/tags/`.
- [`api/tests/test_api_classification.py`](api/tests/test_api_classification.py): Endpoints de taxonomías y opciones de clasificación.
- [`api/tests/test_api_probe.py`](api/tests/test_api_probe.py): Nodos, links y sincronización con el probe de ingesta.
- [`api/tests/test_api_visibility.py`](api/tests/test_api_visibility.py): Matriz de visibilidad por roles (público, interno, confidencial, restringido).

---

### Capa `portal/tests` (Suite de Verificación Funcional del Portal/Site)
Contiene las pruebas funcionales aisladas de plantillas, vistas de descubrimiento, navegación y control de acceso del catálogo público (`portal/views/site/`).

- [`portal/tests/test_site_home.py`](portal/tests/test_site_home.py): Portada (`/`), contadores de activos y motor de búsqueda global (`/search/`).
- [`portal/tests/test_site_catalog_list.py`](portal/tests/test_site_catalog_list.py): Explorador principal de DataSources (`/datasource/`), filtros por dominio/organización y exclusión de bajas lógicas.
- [`portal/tests/test_site_datasource.py`](portal/tests/test_site_datasource.py): Ficha técnica de DataSource, estructuras, columnas, linaje y permisos.
- [`portal/tests/test_site_glossary.py`](portal/tests/test_site_glossary.py): Glosarios institucionales (`/glossaries/`) y fichas de términos semánticos (`/glossary-terms/`).
- [`portal/tests/test_site_organization.py`](portal/tests/test_site_organization.py): Fichas de organizaciones y activos asociados.
- [`portal/tests/test_site_datadomain.py`](portal/tests/test_site_datadomain.py): Fichas de dominios de datos y reglas de visibilidad.
- [`portal/tests/test_site_visibility.py`](portal/tests/test_site_visibility.py): Matriz integral de visibilidad para usuarios anónimos, autenticados y staff.

---

- [`scripts/run_api_tests.py`](scripts/run_api_tests.py): Runner aislado que configura SQLite en memoria y ejecuta la suite de tests de API con reporte en consola.
- [`scripts/run_portal_tests.py`](scripts/run_portal_tests.py): Runner aislado que ejecuta todas las pruebas funcionales de templates y vistas del Portal/Site en memoria.
- [`scripts/capture_visual_snapshots.py`](scripts/capture_visual_snapshots.py): Capturador visual automatizado exhaustivo que levanta un servidor aislado con datos demo completos y captura las 96 pantallas del sistema (Site, Panel, Accounts y API Docs) en Desktop (1440x900) y Mobile (390x844), generando automáticamente la galería interactiva en `docs/visual_snapshots/index.html`.
- [`scripts/compare_visual_snapshots.py`](scripts/compare_visual_snapshots.py): Comparador de regresión visual píxel a píxel contra línea base (baseline) con resaltado de diferencias y flag `--update-baseline`.
- [`scripts/test_schema_drift_simulation.py`](scripts/test_schema_drift_simulation.py): Simulación end-to-end de deriva de esquema y reconciliación no destructiva.
- [`scripts/rl_dev.ps1`](scripts/rl_dev.ps1): Script interactivo y con atajos CLI de PowerShell para ejecutar tests, capturas, línea base y servidor.
- [`docs/comandos_utiles.md`](docs/comandos_utiles.md): Hoja de trucos y comandos completos copiar y pegar para desarrollo y testing.
- [`docs/visual_snapshots/index.html`](docs/visual_snapshots/index.html): Galería visual web interactiva con filtros por módulo, selector Desktop/Mobile, buscador y modal lightbox.

---

## 3. Guía Rápida: "¿Dónde busco o modifico...?"

| Requerimiento / Funcionalidad | Ruta del Archivo |
| :--- | :--- |
| **Definición del modelo DataSource** | [`core/models/dataSource.py`](core/models/dataSource.py) |
| **Gestión de adjuntos y versiones de DataSource** | [`core/models/dataSourceAttachment.py`](core/models/dataSourceAttachment.py) |
| **Modelos de Organizaciones y Dominios** | [`core/models/organization.py`](core/models/organization.py), [`core/models/dataDomain.py`](core/models/dataDomain.py) |
| **Endpoints REST de DataSources** | [`api/viewsets/datasource.py`](api/viewsets/datasource.py) |
| **Serializers de la API REST** | [`api/serializers/`](api/serializers/) |
| **Ejecutor aislado de pruebas de API** | [`scripts/run_api_tests.py`](scripts/run_api_tests.py) |
| **Ejecutor aislado de pruebas de Portal/Site** | [`scripts/run_portal_tests.py`](scripts/run_portal_tests.py) |
| **Capturador de pantallazos visuales** | [`scripts/capture_visual_snapshots.py`](scripts/capture_visual_snapshots.py) |
| **Auditor de regresión visual** | [`scripts/compare_visual_snapshots.py`](scripts/compare_visual_snapshots.py) |
| **Galería de capturas visuales** | [`docs/visual_snapshots/`](docs/visual_snapshots/) |
| **Tests de endpoints REST** | [`api/tests/`](api/tests/) |
| **Tests funcionales de Portal/Site** | [`portal/tests/`](portal/tests/) |
| **Vistas de administración del Panel** | [`panel/views/`](panel/views/) |
| **Rutas administrativas** | [`panel/urls.py`](panel/urls.py) |
| **Include común del `<head>` HTML** | [`core/templates/core/includes/base_head.html`](core/templates/core/includes/base_head.html) |
| **Enrutamiento raíz de URLs** | [`config/urls.py`](config/urls.py) |
| **Consultar relaciones de código con Graphify** | [`.agents/skills/sync-project-tree/scripts/query_relations.py`](.agents/skills/sync-project-tree/scripts/query_relations.py) |
| **Estándares de conector y contrato probe** | [`.agents/skills/probe-connector-standards/SKILL.md`](.agents/skills/probe-connector-standards/SKILL.md) |
| **Depuración sistemática de errores** | [`.agents/skills/systematic-debugging/SKILL.md`](.agents/skills/systematic-debugging/SKILL.md) |
| **Protocolo de QA y captura visual de pantallas** | [`.agents/skills/rl-screen-qa/SKILL.md`](.agents/skills/rl-screen-qa/SKILL.md) |
| **Verificación obligatoria con evidencia** | [`.agents/skills/verification/SKILL.md`](.agents/skills/verification/SKILL.md) |

