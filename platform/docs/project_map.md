# Project Map

## Objetivo

Este documento ayuda a ubicar rápidamente archivos y módulos dentro de RL Catalog.

Debe usarse antes de explorar el repositorio completo.

---

## Estructura principal

```text
platform/
├── accounts/
├── api/
├── config/
├── core/
├── panel/
├── portal/
└── servicedesk/
```

---

## `core`

Dominio principal del sistema.

Usar esta app cuando la tarea involucre:

* Modelos de negocio
* Catálogo de datos
* Organizaciones
* Dominios
* Gobernanza
* Permisos
* Linaje
* Clasificación
* Glosario
* Validaciones reutilizables
* Formularios compartidos

### Carpetas importantes

```text
core/
├── forms/
├── migrations/
├── models/
├── templates/
└── utils/
```

### `core/models/`

Modelos principales del dominio.

Buscar aquí cuando la tarea mencione:

* `DataSource`
* `DataSourceType`
* `Organization`
* `DataDomain`
* `Artifact`
* `Glossary`
* `Classification`
* `PermissionGrant`
* `AccessEvent`
* `Attachment`
* `PublicShareLink`

Regla:

* Los modelos están separados por archivo.
* Los modelos se exportan desde `core/models/__init__.py`.

### `core/forms/`

Formularios usados por el portal.

Buscar aquí cuando la tarea mencione:

* Formularios HTML
* Validación de formularios
* Creación o edición desde portal
* Campos visibles en pantallas Django

### `core/utils/`

Funciones reutilizables.

Buscar aquí cuando la tarea mencione:

* Validación reutilizable
* Seguridad
* Fechas
* Construcción de árboles
* Relaciones entre DataSources
* Contextos compartidos

### `core/templates/`

Contiene templates estructurales puramente transversales al proyecto.

Buscar aquí cuando la tarea mencione:

* Cabeceras globales o `<head>` compartido
* Metadatos comunes o includes genéricos transversales

*Nota: No agregar elementos de layout (`<body>`, sidebar, footer) aquí. La responsabilidad de los layouts pertenece a cada app individual.*

---

## `api`

Capa REST basada en Django REST Framework.

Usar esta app cuando la tarea involucre:

* Endpoints REST
* JSON de respuesta
* Serialización
* Validación de API
* Permisos API
* Swagger / OpenAPI
* Tests de endpoints

### Carpetas importantes

```text
api/
├── permissions/
├── serializers/
├── tests/
└── viewsets/
```

### `api/viewsets/`

CRUD y acciones REST por recurso.

Buscar aquí cuando la tarea mencione:

* Crear endpoint
* Modificar endpoint
* Cambiar lógica REST
* Cambiar queryset expuesto
* Agregar acción a un recurso

### `api/serializers/`

Representación JSON y validaciones de API.

Buscar aquí cuando la tarea mencione:

* Campos de respuesta
* Campos requeridos
* Validación de entrada
* Serialización de relaciones
* Formato JSON

### `api/permissions/`

Reglas de autorización para API.

Buscar aquí cuando la tarea mencione:

* Permisos de endpoint
* Acceso por usuario
* Autorización sobre recursos
* Reglas de lectura/escritura

### `api/tests/`

Pruebas de API.

Buscar aquí cuando la tarea mencione:

* Tests de endpoints
* Respuestas HTTP
* Permisos API
* Casos de serialización

---

## `accounts`

App encargada de identidad, perfil de usuario y autenticación mínima.

Usar esta app cuando la tarea involucre:
* Perfil de usuario (editar, ver)
* Cambio y recuperación de contraseñas
* Autenticación mínima o técnica (fallback para panel/site)

### Carpetas importantes

```text
accounts/
├── templates/accounts/
├── urls.py
├── auth_urls.py
└── views/
```

### `accounts/views/`
Buscar aquí: `profile_views.py`.

### `accounts/urls.py` y `auth_urls.py`
Contiene las rutas de perfil (`/perfil/`) y autenticación (`/accounts/login/`, password reset).

---

## `panel`

App encargada de la interfaz operativa y administrativa. Toda la lógica de servidor (vistas y router) ya ha sido migrada a esta app.

Usar esta app cuando la tarea involucre:

* Formularios y operaciones de administración
* Operaciones CRUD para el catálogo y glosario
* Gobernanza y administración

### Carpetas importantes

```text
panel/
├── templates/panel/
├── urls.py
└── views/
```

### Deuda Técnica
La capa de presentación aún no ha sido migrada completamente. Los templates continúan residiendo en `portal/templates/portal/panel/` y los estáticos en `portal/static/`. Las vistas en `panel/views/` extienden temporalmente de `portal/panel/base.html`.

---

## `portal`

Interfaz web basada en Django Templates.

Usar esta app cuando la tarea involucre:

* Pantallas HTML
* Panel administrativo propio
* Navegación web
* Templates
* CSS
* JavaScript del portal

### Carpetas importantes

```text
portal/
├── static/
├── templates/
├── tests/
└── views/
```

### `portal/views/`

Vistas HTML.

Buscar aquí cuando la tarea mencione:

* Página del portal
* Renderizado HTML
* Contexto para template
* Panel
* Vista pública
* Vista de administración

Subcarpetas:

```text
portal/views/panel/  # Vistas administrativas y operativas (moderadores/staff)
portal/views/site/   # Vistas públicas y de consumo (catálogo, gobernanza pública)
```

### `portal/templates/`

Templates HTML.

Buscar aquí cuando la tarea mencione:

* HTML
* Layout
* Includes
* Panel
* Admin panel
* Componentes visuales

### `portal/static/`

Archivos estáticos editables del portal.

Buscar aquí cuando la tarea mencione:

* CSS
* JavaScript
* Imágenes del portal
* Estilos de páginas
* Componentes visuales

No usar `staticfiles/` para editar estilos.

### `portal/tests/`

Pruebas del portal.

Buscar aquí cuando la tarea mencione:

* Tests de vistas HTML
* Tests de navegación
* Tests del panel

> **Nota futura:** En una fase próxima, se agregará documentación estructurada y almacenamiento histórico de métricas de testing (tiempos totales y por test) para monitorear el rendimiento de las pruebas ejecutadas en este módulo y en el resto del proyecto.

---

## `config`

Configuración principal Django.

Usar esta carpeta cuando la tarea involucre:

* Settings
* URLs globales
* ASGI
* WSGI
* Apps instaladas
* Middleware
* Configuración de DRF
* Configuración de OpenAPI

Archivos esperados:

```text
config/settings.py
config/urls.py
config/asgi.py
config/wsgi.py
```

---

## `servicedesk`

Aplicación separada para solicitudes y procesos operativos.

Usar esta app cuando la tarea involucre:

* Solicitudes de acceso
* Flujos de aprobación
* Atención de requerimientos
* Gestión operativa separada del dominio central

Antes de modificarla, revisar su estado actual y confirmar si está activa en `INSTALLED_APPS`.

---

## Carpetas generadas o no editables

### `staticfiles/`

Carpeta generada por Django.

No editar manualmente.

Los cambios deben realizarse en:

```text
portal/static/
```

---

## Guía rápida por tipo de tarea

### Modificar modelo de dominio

Abrir:

```text
core/models/
core/models/__init__.py
```

Luego, si corresponde:

```text
api/serializers/
api/viewsets/
core/forms/
```

---

### Agregar endpoint REST

Abrir:

```text
api/viewsets/
api/serializers/
api/permissions/
api/urls.py
```

---

### Cambiar respuesta JSON

Abrir:

```text
api/serializers/
api/viewsets/
```

---

### Cambiar permisos API

Abrir:

```text
api/permissions/
api/viewsets/
```

---

### Cambiar pantalla del portal

Abrir:

```text
portal/views/
portal/templates/
portal/static/
```

---

### Cambiar formulario HTML

Abrir:

```text
core/forms/
portal/views/
portal/templates/
```

---

### Cambiar configuración global

Abrir:

```text
config/settings.py
config/urls.py
```

---

### Cambiar documentación OpenAPI

Abrir:

```text
api/viewsets/
api/serializers/
config/settings.py
```

---

---

## Mapa de rutas navegables

> **Regla de mantenimiento crítico:**
> Cada vez que se agregue, renombre o elimine una ruta navegable desde Site, Panel, ServiceDesk o API, debe actualizarse este mapa. 
> Esto previene errores futuros (ej. usar `{% url 'home' %}` cuando la ruta real es `{% url 'inicio' %}`).

Las siguientes tablas documentan las rutas visibles (desde menús, botones principales o breadcrumbs) o contextuales. Rutas internas menores sin acceso desde UI pueden ser omitidas.

### 1. Site (`portal/urls.py`)

| Área | URL | Name | View | Archivo | Template | Punto de entrada | Estado |
|---|---|---|---|---|---|---|---|
| Home | `/` | `inicio` | `home_view` | `site/home_view.py` | `site_home.html` | Sidebar > Inicio | Activa |
| Perfil | `/perfil/` | `perfil` | `profile_view` | `accounts/views/profile_views.py` | `accounts/perfil.html` | Topbar > Perfil | Migrado a accounts |
| Datos | `/datasource/` | `datasource_list` | `datasource_view` | `site/datasource_view.py` | `datasource_list.html` | Sidebar > Explorar | Activa |
| Datos | `/datasource/<code...` | `datasource_detail` | `datasource_detail_view` | `site/datasource_detail_view.py` | `datasource_detail.html` | Acceso contextual | Activa |
| Conocimiento | `/glossaries/` | `glossary_list` | `glossary_detail_view` | `site/glossary_detail_view.py` | `glossary_detail.html` | Sidebar > Glosario | Activa |
| Conocimiento | `/datadomains/` | `datadomain_list` | `datadomains_view` | `site/datadomains_view.py` | `datadomain_list.html` | Sidebar > Dominios | Activa |
| Organización | `/organizations/` | `organization_list` | `organizations_view` | `site/organizations_view.py` | `organizations.html` | Sidebar > Organizaciones | Activa |
| Organización | `/roles/` | `site_roles` | `site_roles_view` | `site/site_roles_view.py` | `roles.html` | Sidebar > Roles | Activa |
| Organización | `/responsables/` | `site_responsables` | `site_responsables_view` | `site/site_responsables_view.py` | `responsables.html` | Sidebar > Responsables | Activa |
| Acceso | `/accesses/` | `site_accesses` | `site_accesses_view` | `site/site_accesses_view.py` | `site_accesses.html` | Sidebar > Mis accesos | Activa |
| Metadatos | `/classifications/` | `site_classifications` | `site_classifications_view` | `site/site_classifications_view.py` | `classifications.html` | Sidebar > Clasificación | Activa |
| Metadatos | `/licences/` | `site_licences` | `site_licences_view` | `site/site_licences_view.py` | `licences.html` | Sidebar > Licencias | Activa |
| Metadatos | `/visibility-levels/`| `site_visibility_levels`| `site_visibility_levels_view`| `site/site_visibility_levels_view.py`| `visibility_levels.html`| Sidebar > Visibilidad | Activa |
| Metadatos | `/tags/` | `site_tags` | `site_tags_view` | `site/site_tags_view.py` | `tags.html` | Sidebar > Etiquetas | Activa |
| Observabilidad| N/A | N/A | N/A | N/A | N/A | Sidebar > Observabilidad | Futura/Oculta |
| Linaje | N/A | N/A | N/A | N/A | N/A | Sidebar > Linaje | Futura/Oculta |

### 2. Panel (`portal/urls_panel.py`)

| Área | URL | Name | View | Archivo | Template | Punto de entrada | Estado |
|---|---|---|---|---|---|---|---|
| Home | `/panel/` | `panel_home` | `panel_home_view` | `panel/panel_home_view.py` | `panel_home.html` | Panel Sidebar | Activa |
| Usuarios | `/panel/users/` | `panel_users` | `panel_user_view` | `panel/panel_user_view.py` | `panel_users.html` | Panel Sidebar | Activa |
| Organización | `/panel/organizations/` | `panel_organizations` | `panel_organization_view` | `panel/panel_organization_view.py`| `panel_organizations.html` | Panel Sidebar | Activa |
| Dominios | `/panel/datadomains/` | `panel_datadomains` | `panel_datadomains_view` | `panel/panel_datadomains_view.py` | `panel_datadomains.html` | Panel Sidebar | Activa |
| Glosarios | `/panel/glossaries/` | `panel_glossaries` | `panel_glossaries_view` | `panel/panel_glossaries_view.py` | `panel_glossaries.html` | Panel Sidebar | Activa |
| ... | ... | ... | ... | ... | ... | ... | ... |
| Etiquetas | `/panel/tags/` | `panel_tags` | `panel_tags_view` | `panel/panel_tags_view.py` | `panel_tags.html` | Panel Sidebar | Activa |
| Licencias | `/panel/licences/` | `panel_licences` | `panel_licences_view` | `panel/panel_licences_view.py` | `panel_licences.html` | Panel Sidebar | Activa |

### 3. ServiceDesk (`servicedesk/urls.py`)

*Nota: Solo visible si `FEATURE_SERVICEDESK_ENABLED=True`. Usa `SERVICEDESK_LAYOUT_MODE="integrated"`.*

| Área | URL | Name | View | Archivo | Template | Punto de entrada | Estado |
|---|---|---|---|---|---|---|---|
| Acceso | `/servicedesk/requests/` | `servicedesk:request_list` | `request_list_view` | `views.py` | `request_list.html` | Sidebar > Mis solicitudes | Activa |
| Acceso | `/servicedesk/requests/new`| `servicedesk:request_create`| `request_create_view`| `views.py` | `request_form.html` | Sidebar > Nueva solicitud | Activa |
| Acceso | `/servicedesk/requests/<id>`| `servicedesk:request_detail`| `request_detail_view`| `views.py` | `request_detail.html` | Acceso contextual | Activa |

### 4. API (`api/urls.py`)

| Área | URL Base | Name | Tipo | Archivo | Estado |
|---|---|---|---|---|---|
| Swagger | `/api/docs/` | `schema-swagger-ui` | Documentación | `api/urls.py` | Activa |
| Endpoints| `/api/v1/...` | N/A | ViewSets | `api/viewsets/...` | Activa |

---

## Estrategia de búsqueda para agentes

Antes de abrir muchos archivos o hacer búsquedas globales, sigue este orden:

1. Consultar este documento (`docs/project_map.md`).
2. Consultar el archivo de URLs correspondiente para encontrar la vista exacta y el nombre de la ruta (evita suposiciones como `url 'home'` vs `url 'inicio'`):
   - `portal/urls.py` (Site público)
   - `portal/urls_panel.py` (Panel operativo)
   - `servicedesk/urls.py` (Flujos de solicitudes)
   - `api/urls.py` (Endpoints REST)
3. Usar Graphyfi AST (ej. comando `graphify path "A" "B"`) si el mapa no basta para entender las relaciones o herencias.
4. Sólo después usar búsqueda amplia por archivos (grep).
