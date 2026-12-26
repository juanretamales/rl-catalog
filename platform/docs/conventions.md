# Conventions

## Objetivo

Este documento define convenciones para trabajar en RL Catalog.

Debe usarse como referencia antes de modificar código, crear modelos, agregar endpoints o reorganizar módulos.

---

## Principios generales

* Mantener separación entre dominio, API y portal.
* Evitar lógica de negocio en templates.
* Evitar lógica de negocio compleja en ViewSets.
* Preferir módulos pequeños y específicos.
* No recorrer ni modificar carpetas generadas.
* Documentar cambios estructurales cuando afecten el dominio.

---

## Auditorías

* Las auditorías son documentos temporales de análisis.
* Su finalidad es apoyar una revisión o una toma de decisiones.
* Una vez que sus conclusiones son incorporadas en la documentación oficial, la auditoría debe eliminarse.
* La documentación oficial es la única fuente de verdad del proyecto.
* No deben mantenerse auditorías que dupliquen información ya documentada.

---

## Aplicaciones Django

### `core`

Contiene el dominio principal.

Debe incluir:

* Modelos
* Formularios
* Utilidades reutilizables
* URLs propias cuando correspondan
* Templates visuales compartidos estrictamente transversales (ej. `<head>` común)

No debe depender de lógica específica del portal ni de la API.

**Nota de Presentación Transversal:**
`core` provee `core/templates/core/includes/base_head.html` como el include oficial para el `<head>` compartido. `core` puede albergar includes visuales compartidos solo si son transversales y no tienen lógica específica de site/panel/portal/accounts. El layout (`<body>`, sidebar, topbar, footer) y su navegación siguen siendo responsabilidad de cada aplicación. La referencia a `portal/css/theme.css` allí sigue siendo compartida temporal. Esta centralización no fuerza a que site y panel tengan UX distinta.

---

### `accounts`

Contiene la gestión de identidad, perfil y autenticación.

Debe incluir:

* Vistas y endpoints de perfil de usuario.
* Login técnico mínimo y logout.
* Flujo de recuperación de contraseña.

No debe contener UX compleja si el portal/site ya provee una mejor experiencia. Su objetivo es la independencia de sesión.

---

### `api`

Contiene la capa REST.

Debe incluir:

* ViewSets
* Serializers
* Permisos
* Vistas API personalizadas
* Tests de endpoints

La API puede usar modelos de `core`, pero no debe definir el dominio.

---

### `portal`

Contiene la interfaz web basada en Django Templates.

Debe incluir:

* Vistas HTML
* Templates
* CSS
* JavaScript propio del portal
* Tests de navegación o panel

El portal no debe contener lógica de dominio compleja.

---

### `config`

Contiene configuración global del proyecto.

Debe incluir:

* `settings.py`
* `urls.py`
* `asgi.py`
* `wsgi.py`

No debe contener lógica de negocio.

---

### `servicedesk`

Aplicación separada para procesos operativos y solicitudes.

Actualmente debe tratarse como módulo independiente.

No mezclar su lógica directamente dentro de `core` salvo que el concepto pertenezca al dominio principal.

---

## Modelos

Los modelos principales viven en:

```text
core/models/
```

Convención actual:

* Un modelo principal por archivo.
* Nombre de archivo en estilo camelCase según convención existente.
* Los modelos deben exportarse desde `core/models/__init__.py`.
* No volver a crear un `core/models.py` monolítico.
* No duplicar modelos entre `core` y `api`.

Ejemplo:

```text
core/models/dataSource.py
core/models/dataSourceType.py
core/models/organization.py
core/models/dataDomain.py
```

Al crear un modelo nuevo:

1. Crear archivo en `core/models/`.
2. Importarlo en `core/models/__init__.py`.
3. Crear migración.
4. Crear serializer si será expuesto por API.
5. Crear ViewSet si tendrá CRUD REST.
6. Registrar ruta en `api/urls.py` si corresponde.
7. Crear formulario si será usado por el portal.

---

## Formularios

Los formularios viven en:

```text
core/forms/
```

Convención actual:

* Un formulario por entidad o caso de uso.
* Nombre de archivo con sufijo `Form`.
* Mantener formularios separados de modelos y vistas.

Ejemplo:

```text
core/forms/dataSourceForm.py
core/forms/organizationForm.py
core/forms/dataSourceTypeForm.py
```

---

## API

La API vive en:

```text
api/
```

Estructura principal:

```text
api/
├── serializers/
├── viewsets/
├── permissions/
├── tests/
├── urls.py
└── views.py
```

### ViewSets

Los ViewSets viven en:

```text
api/viewsets/
```

Convenciones:

* Un ViewSet por recurso principal.
* Usar `ModelViewSet` para CRUD estándar.
* Evitar lógica de negocio compleja dentro del ViewSet.
* Reutilizar clases base cuando exista patrón común.
* Registrar el ViewSet en `api/urls.py`.

Ejemplo:

```text
api/viewsets/datasource.py
api/viewsets/organization.py
api/viewsets/datadomain.py
```

---

### Serializers

Los serializers viven en:

```text
api/serializers/
```

Convenciones:

* Un serializer por recurso principal o caso de uso.
* Mantener validaciones de entrada en serializers cuando sean propias de la API.
* No poner lógica de dominio compleja en serializers.
* Exportar serializers desde `api/serializers/__init__.py` cuando corresponda.

Ejemplo:

```text
api/serializers/datasource.py
api/serializers/organization.py
api/serializers/datadomain.py
```

---

### Permisos

Los permisos viven en:

```text
api/permissions/
```

Convenciones:

* Separar permisos reutilizables por dominio o recurso.
* Evitar permisos inline dentro de ViewSets cuando puedan reutilizarse.
* Mantener reglas de autorización claras y explícitas.

---

### URLs de API

Las rutas principales de API se registran en:

```text
api/urls.py
```

Convenciones:

* Usar `DefaultRouter` para CRUD estándar.
* Usar `path()` para endpoints personalizados.
* Mantener nombres de rutas consistentes y en plural.

Ejemplo:

```text
datasources
organizations
datadomains
datasourcetypes
```

---

## Portal (Legacy) y Panel

El portal monolítico vive en:

```text
portal/
```

Actualmente, el sistema está separando la operación hacia la app `panel/`:

```text
panel/
```

Estructura de separación funcional completada (Fase 1 Lógica de Servidor):

```text
portal/
├── views/ (Vistas del sitio público. La carpeta 'views/panel/' está deprecada/inactiva)
├── templates/ (Deuda técnica: los templates del panel siguen aquí temporalmente)
├── static/ (Deuda técnica: estáticos compartidos)
└── urls.py (Router del sitio)

panel/
├── views/ (Contiene el 100% de la lógica de vistas operativas)
└── urls.py (Router oficial del panel)
```

Convenciones:

* Separar vistas operativas/administrativas hacia la app `panel`.
* No agregar vistas nuevas a `portal/views/`.
* Usar templates para presentación, no para lógica de dominio.
* Mantener CSS separado por base, layout, componentes y páginas.
* No usar archivos de `staticfiles/` como fuente editable.

### Reglas de Separación entre site y panel
1. `site` y `panel` pueden compartir UX, estilos, Bootstrap, patrones visuales e incluso componentes similares. No asumir que una pantalla debe verse distinta por estar en `site` o `panel`.
2. La diferencia principal es funcional: `site` es para lectura, consulta y descubrimiento. `panel` es para operación, administración y modificación.
3. No eliminar archivos por parecer duplicados.
4. Solo eliminar archivos si: existe reemplazo funcional validado, no quedan imports activos, no quedan rutas activas y `python manage.py check` pasa exitosamente.
5. Los templates todavía pueden residir en `portal/templates/...` temporalmente aunque las vistas estén en `panel/views/`.

---

## Static files

Archivos editables del portal:

```text
portal/static/
```

Archivos generados por Django:

```text
staticfiles/
```

Reglas:

* No editar manualmente `staticfiles/`.
* `staticfiles/` puede regenerarse con `collectstatic`.
* Los cambios visuales deben hacerse en `portal/static/`.

---

## URLs globales

La configuración global de rutas está en:

```text
config/urls.py
```

Convención actual:

```text
/admin/        -> Django Admin
/api/schema/   -> OpenAPI schema
/api/          -> Swagger UI, api.urls y core.urls
/api/redoc/    -> Redoc
/              -> portal.urls
```

Reglas:

* No agregar lógica de negocio en `config/urls.py`.
* Registrar rutas de aplicación dentro de la app correspondiente.
* Mantener `config/urls.py` como punto de composición global.

---

## Autenticación y permisos

El proyecto usa un modelo de usuario personalizado:

```text
AUTH_USER_MODEL = core.User
```

Convenciones:

* No usar directamente `django.contrib.auth.models.User`.
* Referenciar usuarios mediante `settings.AUTH_USER_MODEL` o `get_user_model()`.
* Mantener permisos de API en `api/permissions/`.
* Mantener reglas de dominio separadas de reglas de presentación.

---

## OpenAPI

La documentación de API usa `drf-spectacular`.

Rutas:

```text
/api/schema/
/api/
/api/redoc/
```

Convenciones:

* Mantener documentación de endpoints alineada con serializers y ViewSets.
* Cuando un enum genere conflicto de nombre, resolverlo en `SPECTACULAR_SETTINGS`.
* No documentar manualmente endpoints que puedan describirse desde serializers, salvo que requieran precisión adicional.

---

## Migraciones

Convenciones:

* Generar migraciones después de cambios en modelos.
* No editar migraciones antiguas ya aplicadas salvo en desarrollo local controlado.
* Mantener migraciones dentro de la app correspondiente.
* Revisar nombres de migración cuando Django genere nombres poco claros.

Ubicaciones:

```text
core/migrations/
api/migrations/
portal/migrations/
servicedesk/migrations/
```

---

## Tests

Ubicaciones actuales:

```text
api/tests/
portal/tests/
```

Convenciones:

* Tests de endpoints REST en `api/tests/`.
* Tests de navegación, panel o vistas HTML en `portal/tests/`.
* Tests de dominio pueden ubicarse en `api/tests/` o migrarse a `core/tests/` si crecen.
* Preferir nombres explícitos con prefijo `test_`.

---

## Utilidades

Las utilidades compartidas viven en:

```text
core/utils/
```

Convenciones:

* Crear utilidades pequeñas y reutilizables.
* No poner lógica específica de una vista en `core/utils/`.
* Nombrar archivos según la responsabilidad.

Ejemplos actuales:

```text
content_utils.py
context_utils.py
datasource_relation_utils.py
datasource_type_tree.py
date_utils.py
security_utils.py
validation_utils.py
```

---

## DataSourceType

`DataSourceType` representa tipos técnicos o funcionales de activos.

Convenciones:

* Usar `code` como identificador técnico único.
* Mantener códigos en `snake_case`.
* Usar jerarquía padre-hijo cuando corresponda.
* No reutilizar tipos SQL para tecnologías con estructura distinta.
* Especializar tipos cuando cambie la jerarquía o la metadata.
* Mantener consistencia entre tipos equivalentes.

Ejemplos:

```text
postgresql_table
oracle_table
mongodb_collection
```

Al agregar un nuevo tipo:

1. Definir jerarquía.
2. Definir `code`.
3. Definir nombre y descripción.
4. Definir `json_schema` si aplica.
5. Mantener compatibilidad con tipos existentes.
6. Evitar romper relaciones actuales.

---

## Convenciones de nombres

### Modelos

Usar nombres descriptivos en singular:

```text
DataSource
DataSourceType
DataDomain
Organization
```

### Archivos de modelos

Mantener la convención existente:

```text
dataSource.py
dataSourceType.py
dataDomain.py
```

### API routes

Usar plural y minúsculas:

```text
datasources
datasourcetypes
organizations
datadomains
```

### Formularios

Usar sufijo `Form`:

```text
dataSourceForm.py
organizationForm.py
```

---

## Qué evitar

* No mezclar lógica de API dentro de `core`.
* No mezclar lógica de portal dentro de `core`.
* No crear modelos nuevos en `api`.
* No editar `staticfiles/` manualmente.
* No crear archivos monolíticos si ya existe estructura modular.
* No duplicar serializers o ViewSets sin necesidad.
* No agregar rutas globales en `config/urls.py` si pertenecen a una app.
* No asumir que `servicedesk` está integrado completamente sin revisar su estado.
* No documentar funcionalidades planificadas como si estuvieran implementadas.

---

## Flujo recomendado para cambios

### Cambio de dominio

1. Revisar `docs/domain_model.md`.
2. Revisar `core/models/`.
3. Modificar o crear modelo.
4. Actualizar `core/models/__init__.py`.
5. Crear migración.
6. Agregar serializer y ViewSet si aplica.
7. Actualizar documentación si cambia el modelo conceptual.

### Cambio de API

1. Revisar `docs/project_map.md`.
2. Revisar `api/viewsets/`.
3. Revisar `api/serializers/`.
4. Modificar permisos si aplica.
5. Registrar rutas si corresponde.
6. Agregar o ajustar tests.

### Cambio de portal

1. Revisar `portal/views/`.
2. Revisar `portal/templates/`.
3. Revisar `portal/static/`.
4. Evitar cambios en `staticfiles/`.
5. Agregar tests si modifica navegación o panel.

---

## Regla general para agentes

Antes de explorar el repositorio completo:

1. Leer `README.md`.
2. Leer `docs/project_map.md`.
3. Leer `docs/architecture.md`.
4. Leer `docs/domain_model.md`.
5. Leer este documento.

Después, abrir solo los archivos relacionados con la tarea.
