# Assistant Context (RL Catalog)
**IMPORTANTE PARA IA**: Lee este documento antes de tomar cualquier decisión arquitectónica o proponer cambios estructurales.

## 1. Reglas Arquitectónicas Vigentes
RL Catalog es un catálogo de datos institucional, no un explorador universal.
- **`core`**: Contiene exclusivamente el dominio compartido. Reglas de negocio, Modelos, JSON Schemas lógicos. No realiza conexiones de red.
- **`api`**: Capa REST (DRF). Contendrá en el futuro la automatización y conectores reales.
- **`panel`**: Nueva UI de administración (Django templates + HTMX/JS clásico). Vistas operativas y CRUD.
- **`site`**: UI pública de descubrimiento y consumo (futuro).
- **`portal`**: Capa *legacy*. Actualmente aloja las URLs base y estáticos compartidos. NO AGREGAR lógica operativa aquí.

## 2. Decisiones Congeladas
- **Validaciones**: Se realizan centralmente en `Modelo.clean()` (ej. `DataSource.clean()`). Ni `api` ni `panel` deben bypassar el `clean()` del modelo.
- **Infraestructura**: Puertos, IPs, URLs, SIDs técnicos viven en `TechnicalAsset` y su relación `DataSourceLocation`. **Jamás en `DataSource.metadata`**.
- **Metadatos Lógicos**: `DataSource.metadata` es estrictamente para identificar el contenedor lógico (ej. `database_name`, `schema_default`) validado pasivamente vía JSON Schema.

## 3. Estado de DataSourceHandlers (V1)
Se implementó un patrón Strategy (Registry) pasivo:
- **Implementados**: `generic`, `postgresql`, `oracle`, `rest_service`.
- **Regla V1**: Sin discovery, sin conexiones activas, JSON Schema cerrado (`additionalProperties: false`).
- **Pendiente**: Jerarquía intermedia (`DatabaseDataSourceHandler`, etc.) y firma `import_inventory()` pasiva.

## 4. Qué NO debe hacerse
- No mezclar infraestructura en metadata.
- No hacer commits/git push.
- No implementar V2 (discovery automático, sincronización, conexiones) sin confirmación explícita.
- No unificar `panel` (densidad operativa) y `site` (descubrimiento limpio). Tienen propósitos UI diferentes, aunque compartan CSS.
- No crear dependencias de `api` hacia `panel` o `portal`.

## 5. Orden de Lectura Recomendado
1. `docs/assistant_context.md` (Este documento).
2. `docs/architecture_status.md` (Estado actual real).
3. `docs/architecture.md` y `docs/domain_model.md` (Conceptos base).
4. `docs/design/datasource_handlers_model.md` (Diseño técnico de los handlers).
