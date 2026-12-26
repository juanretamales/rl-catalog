# 🧩 API — RL Catalog Catalog

Este módulo contiene la capa de API del sistema RL Catalog, construida sobre **Django REST Framework (DRF)** y diseñada bajo principios de:

* modularidad
* separación de responsabilidades
* claridad estructural
* escalabilidad

La API expone los recursos del sistema mediante dos enfoques complementarios:

1. **ViewSets (CRUD estándar)**
2. **Views (lectura optimizada y lógica personalizada)**

---

# 🏗️ Arquitectura General

```text
api/
├── urls/          → Definición de endpoints
├── viewsets/      → CRUD por recurso (ModelViewSet)
├── views/         → Endpoints personalizados (APIView)
├── serializers/   → Transformación y validación de datos
├── permissions/   → Control de acceso
├── filters/       → Filtros reutilizables
├── pagination/    → Configuración de paginación
├── schemas/       → Documentación OpenAPI (drf-spectacular)
└── services/      → Lógica de negocio y consultas complejas
```

---

# 🧩 1. ViewSets — CRUD por recurso

📁 `api/viewsets/`

## Responsabilidad

Exponer modelos como recursos REST estándar.

## Características

* Basados en `ModelViewSet`
* Incluyen automáticamente:

  * `list`
  * `retrieve`
  * `create`
  * `update` / `partial_update`
  * `destroy`
* Usan routers para generar URLs automáticamente

## Convención

* Un ViewSet por modelo principal
* No incluir lógica de negocio compleja
* No incluir queries pesadas

## Ejemplo

```http
GET    /api/v1/datasources/
GET    /api/v1/datasources/{id}/
POST   /api/v1/datasources/
PATCH  /api/v1/datasources/{id}/
DELETE /api/v1/datasources/{id}/
```

---

# 🧠 2. Views — Endpoints personalizados

📁 `api/views/`

## Responsabilidad

Implementar endpoints no estándar orientados a:

* consultas optimizadas
* dashboards
* búsquedas
* agregaciones
* lógica específica de negocio

## Características

* Basados en `APIView` o `GenericAPIView`
* No representan directamente una tabla
* Pueden usar ORM, SQL o services

## Ejemplo

```http
GET /api/v1/datasources/summary/
GET /api/v1/datasources/catalog/
GET /api/v1/dashboard/
```

---

# 🔄 Patrón utilizado: CQRS (light)

Separación conceptual:

| Tipo               | Implementación   |
| ------------------ | ---------------- |
| Escritura (CRUD)   | ViewSets         |
| Lectura optimizada | Views + Services |

## Beneficios

* Mejor performance
* Mayor claridad
* Menor acoplamiento
* Escalabilidad

---

# 📦 3. Serializers

📁 `api/serializers/`

## Responsabilidad

* Validar datos de entrada
* Definir la representación JSON de salida

## Convención

No usar un serializer por modelo, sino por caso de uso.

## Ejemplos

* `DataSourceListSerializer`
* `DataSourceDetailSerializer`
* `DataSourceWriteSerializer`
* `DataSourceSummarySerializer`

---

# 🔐 4. Permissions

📁 `api/permissions/`

## Responsabilidad

Definir reglas de acceso:

* quién puede ver
* quién puede editar
* quién puede eliminar

## Ejemplo

* solo usuarios autenticados pueden ver
* solo staff puede crear
* solo superuser puede eliminar

---

# 🔍 5. Filters

📁 `api/filters/`

## Responsabilidad

Gestionar filtros reutilizables desde query params.

## Ejemplo

```http
GET /api/v1/datasources/?status=PUBLISHED
GET /api/v1/datasources/?organization_id=1
GET /api/v1/datasources/?search=oracle
```

---

# 📄 6. Pagination

📁 `api/pagination/`

## Responsabilidad

* Definir tamaño de página
* Controlar límites
* Estandarizar respuestas paginadas

---

# 📚 7. Schemas (Swagger / OpenAPI)

📁 `api/schemas/`

## Responsabilidad

Documentar la API utilizando **drf-spectacular**:

* `@extend_schema`
* parámetros
* ejemplos
* responses

## Convención

* Separar documentación cuando crece mucho
* Mantener ViewSets limpios

## Tags recomendados

### Por recurso

* `DataSources`
* `Organizations`
* `Artifacts`

### Por vistas

* `DataSource Views`
* `Dashboard`
* `Search`

---

# 🧠 8. Services

📁 `api/services/`

## Responsabilidad

Contener lógica de negocio y consultas complejas:

* queries pesadas
* agregaciones
* lógica reutilizable

## Ejemplos

```python
get_datasource_summary()
get_dashboard_metrics()
```

## Beneficio

Evita lógica en views y mejora la mantenibilidad.

---

# 🌐 9. URLs

📁 `api/urls/`

## Responsabilidad

Definir rutas de la API:

* `routers` para ViewSets
* `path()` para views personalizadas

## Convención

* Separar por dominio
* Mantener claridad en endpoints

---

# 📐 Convenciones de diseño de endpoints

## Recursos

```http
/api/v1/datasources/
```

## Métodos HTTP

```http
GET    → obtener
POST   → crear
PATCH  → actualizar
DELETE → eliminar
```

## Filtros

```http
/api/v1/datasources/?status=PUBLISHED
```

## Acciones de negocio

```http
POST /api/v1/datasources/{id}/publish/
POST /api/v1/access-requests/{id}/approve/
```

## Versionado

```http
/api/v1/
```

---

# 🚀 Principios del módulo API

* Separación clara de responsabilidades
* Modularidad (muchos archivos pequeños)
* Código legible y mantenible
* Sin lógica de negocio en ViewSets
* Sin queries pesadas en views
* Documentación integrada (OpenAPI)
* Escalabilidad desde el diseño

---

# 🧩 Filosofía

La API está diseñada para:

* ser entendida rápidamente
* escalar sin reestructuraciones grandes
* separar claramente CRUD de lógica de negocio
* facilitar integración con frontend (Vue, IA, etc.)
