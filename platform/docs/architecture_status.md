# Estado Actual de la Arquitectura (RL Catalog)

## Resumen Ejecutivo
RL Catalog se encuentra en un estado funcional avanzado. La estructura del dominio de datos está definida y operando mediante Django. La separación funcional de capas UI (`panel` vs `site`/`portal`) y de la API REST está asentada.

## 1. Capas y Módulos
- **`core`**: Estable. Modelos implementados. Validaciones centralizadas (`DataSource.clean()`). Infraestructura handler V1 lista.
- **`api`**: Estable. Serializers usando el `clean()` del modelo. Autenticación JWT configurada. Funcionalidad V1 completa (sin sincronizadores V2 todavía).
- **`panel`**: En refactor activo pero operativo. Vistas basadas en clases centralizadas aquí para la administración del catálogo.
- **`portal`**: En proceso de desmantelamiento operativo. Queda como contenedor de layouts compartidos (`theme.css`) y ruteador principal.
- **`site`**: Planeado. Contendrá las vistas de solo lectura y descubrimiento.
- **`accounts`**: Estable. Identidad, perfiles, y fallback de login técnico.

## 2. Dominio de Datos
- **Entidades Activas**: `DataSource`, `DataSourceType`, `DataSourceLocation`, `TechnicalAsset`, `Glossary`, `Term`, `Tag`, `Classification`, `Organization`, `Domain`.
- **Relaciones (Linaje)**: Implementadas manuales vía `Artifact` (consumer/producer) y `DataSourceRelationship`.

## 3. DataSource Handlers
- **Estado**: V1 implementada.
- **Registry**: Funcional y cargado en `core/apps.py`.
- **Implementaciones Pasivas**: `postgresql`, `oracle`, `rest_service`, `generic`.
- **Brecha Detectada**: Falta refactorizar una capa abstracta intermedia (ej. `DatabaseDataSourceHandler`) antes de agregar más conectores.

## 4. UI y UX
- Múltiples auditorías recientes homogeneizaron el diseño de las Cards y Breadcrumbs en el Panel.
- Separación estricta entre la densidad operativa del Panel (formularios, configuraciones) y la legibilidad del Site.

## Últimas decisiones arquitectónicas

- 2026-07-05
  - Pipeline pasa oficialmente a Artifact.
  - Inventory reemplaza conceptualmente a import_structures().
  - Se adopta ObjectStorageDataSourceHandler como nombre futuro.