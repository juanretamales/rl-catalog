# Architecture

## Resumen

RL Catalog es una plataforma extensible para catálogo, gobernanza y gestión de activos de datos.

La arquitectura conceptual sitúa a `core` como el núcleo obligatorio, rodeado de módulos opcionales de consumo y extensión:

1. **Dominio (`core`)**: Obligatorio. Contiene los modelos y reglas de negocio.
2. **Identidad (`accounts`)**: Obligatorio para sesión. Perfil y autenticación mínima/fallback.
3. **Site (`site`/`portal`)**: Opcional. Interfaz pública y de consumo para usuarios finales. (Actualmente en migración desde `portal` a app propia `site`).
4. **Panel (`panel`)**: Opcional. Interfaz operativa y CRUD para administradores. Ya contiene la gestión principal de DataSource y Glossary.
5. **API (`api` y `core.urls`)**: Opcional. Capa REST base.
6. **Plugins**: Opcionales. Módulos que extienden la plataforma (ej. `servicedesk`).

**Regla de Oro:** Todos los módulos (Site, Panel, API, Plugins) pueden depender de `core`. Sin embargo, `core` **nunca** debe depender de Site, Panel, API ni de ningún Plugin. Los plugins no deben ser un requisito para que `core` funcione.

Todo DataSource debe ser capaz de producir un Inventory, aunque su forma de obtenerlo dependa del tipo de DataSource y de las capacidades implementadas por su Handler.

```mermaid
flowchart TD

Site[Site Web opcional]
Panel[Panel Web opcional]
API[API REST opcional]
Core[Core Dominio obligatorio]
Plugins[Plugins opcionales]

Site --> Core
Panel --> Core
API --> Core
Plugins --> Core
Accounts --> Core
Site --> Accounts
Panel --> Accounts
```

---

## Dominio

El dominio principal del sistema reside en `core`.

`core` contiene modelos separados por archivo dentro de `core/models/`.

Responsabilidades principales:

* Activos de datos
* Tipos de activos
* Organizaciones
* Dominios de datos
* Gobernanza
* Permisos
* Linaje
* Clasificación
* Glosario
* Metadata técnica
* Enlaces públicos

Los modelos se importan desde `core/models/__init__.py` para exponerlos como parte del dominio central.

A nivel de presentación, `core` proporciona `core/templates/core/includes/base_head.html` como el include oficial para el `<head>` compartido. `core` puede contener includes visuales compartidos solo si son estrictamente transversales (como metas, dependencias base, o la invocación de `portal/css/theme.css` que sigue siendo static compartido temporal). El `<body>`, layout y navegación (sidebar, topbar, footer) siguen siendo responsabilidad exclusiva de cada app específica. Esta centralización no implica que site y panel deban tener UX distinta.

---

## Accounts

La aplicación `accounts` centraliza la identidad y el acceso.

Responsabilidades principales:
* Perfil de usuario (`/perfil/`)
* Cambio y recuperación de contraseña
* Login técnico mínimo y fallback (`/accounts/login/`)

**Nota importante:** `accounts` no debe reemplazar el login visual principal si `site` o `portal` proveen una experiencia de usuario (UX) rica. Su propósito es garantizar la independencia de la sesión para herramientas como el `panel`, sin depender del portal web completo.

---

## API

La capa API se construye sobre Django REST Framework.

Hay dos puntos principales de exposición:

```text
/api/ -> api.urls
/api/ -> core.urls
```

Responsabilidades:

* Exponer endpoints REST
* Serializar modelos
* Validar datos de entrada
* Aplicar permisos
* Documentar la API mediante drf-spectacular

La documentación OpenAPI está disponible mediante:

```text
/api/schema/
/api/
/api/redoc/
```

---

## Portal (Legacy) y Apps Separadas (Site/Panel)

Históricamente `portal` implementaba la interfaz web monolítica. Actualmente se encuentra en un proceso de separación arquitectónica estricta hacia aplicaciones dedicadas:

- `site`: Próxima app para el catálogo de lectura pública y descubrimiento.
- `panel`: App actual para toda la operación administrativa (CRUD de DataSource, Glosarios, etc.). Toda la lógica de servidor ya ha sido migrada a esta app, teniendo a `panel/urls.py` como su router oficial.

**Deuda Técnica Actual**:
- `portal` queda como un contenedor "legacy" temporal. Ha sido purgado de lógica operativa, y no debe recibir nuevas vistas de panel ni acciones que modifiquen el estado.
- La capa visual (layouts y templates operativos) todavía reside temporalmente en `portal/templates/portal/panel/` y los estáticos en `portal/static/` hasta que se finalice su migración.

El portal se monta desde la raíz del sitio:

```text
/
```

### Reglas de Separación (Site, Panel, API)

RL Catalog separa sus responsabilidades en tres rutas conceptuales principales.
*Nota: La migración inicial del dominio DataSource desde Site hacia Panel ya fue realizada con éxito, estableciendo el patrón de separación operativa.*

* `/` (Site): Orientado al consumo por usuarios finales. **El site no ejecuta acciones de modificación directa.**
  * Descubrir
  * Navegar
  * Leer
  * Solicitar acceso

* `/panel` (Panel): Orientado a la administración y operación. **Toda acción de modificación debe ocurrir dentro del panel.**
  * Crear
  * Editar
  * Gobernar
  * Administrar

* `/api` (API): Exposición de capacidades programáticas e integraciones externas mediante REST.

**Regla de Transición (UX):** El site puede enlazar hacia el panel para gestionar el objeto actual (ej. acción "Gestionar en panel"), pero las operaciones de modificación solo ocurren dentro del panel. Si el usuario no cuenta con permisos, o si la ruta de panel aún no está implementada, el enlace se oculta. No debe llamarse "Editar" en el site para no generar la expectativa de edición in-place.

El portal se divide en dos grandes áreas funcionales:

1. **Site (`portal/site`)**: Interfaz pública y de consumo para usuarios finales. Permite descubrir, buscar y explorar el linaje de los datos. También incluye apartados de gobernanza pública (como "Roles y Responsables").
2. **Panel Operativo (`portal/panel`)**: Interfaz de administración para usuarios `staff` y moderadores. Permite gestionar metadatos, glosarios, catálogos base, y administrar permisos. No debe depender del Django Admin estándar.

### Arquitectura de Navegación y Layouts

Para mantener consistencia, el Portal define 4 patrones de layout principales:

1. **Simple Sidebar**: Layout clásico con un menú lateral izquierdo estandarizado (`base.html` + `sidebar.html`) y contenido principal a la derecha. Utilizado para vistas genéricas como listas de "Roles y Responsables".
2. **Double Sidebar**: Usado cuando se requiere navegación en dos niveles (ej. Menú principal a la izquierda, menú de contenido específico al centro, contenido a la derecha).
3. **Triple Layout**: Estructura de alta densidad (ej. OpenMetadata) con un sidebar, lista de elementos y panel de detalle rápido a la derecha.
4. **Focus Mode**: Usado para pantallas de detalle complejo (ej. `DataSource` detail, relations, governance). Remueve el sidebar genérico para enfocarse en el contenido del activo y su navegación interna por pestañas.

---

## Service Desk (Primer Plugin Oficial)

`servicedesk` existe como aplicación Django separada para solicitudes y procesos operativos de acceso. Es el **primer plugin oficial opcional** de la plataforma.

Actualmente no está activa en `INSTALLED_APPS` por defecto y se integra manualmente activándola de forma controlada mediante la flag `FEATURE_SERVICEDESK_ENABLED`.

Actualmente `servicedesk` expone UI, pero la exposición de su API queda como deuda técnica para el futuro (asociada a una potencial validación de `FEATURE_API_ENABLED`).

### Layout Mode

La dependencia visual actual entre `servicedesk` y el portal (sidebar, topbar) está controlada por configuración intencional y se asume como un paso intermedio válido:

* `SERVICEDESK_LAYOUT_MODE = "integrated"`: Usa el layout del Site. (Único modo soportado actualmente).
* `SERVICEDESK_LAYOUT_MODE = "standalone"`: Reservado para el futuro, donde `servicedesk` podrá funcionar como una interfaz 100% independiente.

---

## Arquitectura de Plugins (Visión Futura)

A futuro, se busca evolucionar de integraciones manuales controladas por flags hacia un sistema dinámico de plugins.

### Plugin Registry
Los plugins se declararán explícitamente en configuración:
```python
RL_PLUGINS = [
    "servicedesk",
    "costs",
]
```
Un registro futuro (`PluginRegistry`) permitirá a estas apps inyectar dinámicamente:
* Entradas de menú en Site y Panel
* Pestañas (Tabs) en DataSource Detail
* Widgets de Dashboard
* Rutas UI y rutas API
* Permisos y hooks de eventos propios

### Navegación y Hooks
El hardcoding actual en templates (ej. `sidebar.html`) evolucionará hacia un `MenuRegistry` cuando exista al menos un segundo plugin. Hooks planeados:
* `site_sidebar`
* `panel_sidebar`
* `datasource_tabs`
* `topbar_actions`
* `api_routes`

### API Extensible
Dado que la API es opcional, los plugins sólo expondrán endpoints si la API global está habilitada. En la arquitectura final, la app `api` no importará a los plugins directamente. Cada plugin registrará su router en su propio espacio:
* `servicedesk.api.urls`
* `costs.api.urls`

### Cambios explícitamente diferidos
Actualmente **NO** se implementará:
* `PluginRegistry`, `MenuRegistry`, `ApiRegistry`, `TabRegistry`.
* Migración de `FEATURE_SERVICEDESK_ENABLED` hacia `RL_PLUGINS`.
* Desacoplamiento completo de ServiceDesk respecto al layout Site.
* Marketplace de plugins ni carga dinámica insegura de código en tiempo de ejecución.

---

## Configuración

`config` centraliza la configuración principal del proyecto Django.

Responsabilidades:

* `settings.py`
* `urls.py`
* `asgi.py`
* `wsgi.py`

`config.urls` conecta:

* Django Admin
* OpenAPI / Swagger / Redoc
* `api.urls`
* `core.urls`
* `portal.urls`

---

## Observabilidad del Proceso de Testing

Principios:

* No asumir causas de lentitud.
* Basar decisiones en métricas históricas.
* Comparar tiempos por test además de tiempos totales.
* Mantener contexto de infraestructura cuando corresponda.

---

## Principios arquitectónicos

* `core` concentra el dominio y debe evitar lógica específica de UI o API.
* `api` expone recursos y lógica REST.
* `portal` implementa la experiencia web basada en templates.
* `config` solo coordina configuración y rutas globales.
* `servicedesk` debe mantenerse separado del dominio central mientras su flujo no esté estabilizado.
* La lógica de negocio reusable debe permanecer fuera de templates y vistas HTML.
