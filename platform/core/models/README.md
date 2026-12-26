# 📘 RL Catalog — Catálogo Institucional de Datos

## 📌 Descripción General

RL Catalog es una plataforma de catálogo de datos inspirada en CKAN y OpenMetadata, diseñada para entornos institucionales donde la prioridad es:

* Gobierno de datos
* Trazabilidad
* Seguridad
* Auditoría
* Flexibilidad
* Evolución gradual

A diferencia de otras soluciones, RL Catalog adopta un enfoque **Data First**, donde:

> El catálogo no impone estructura: facilita gobernanza sobre activos reales.


1. ¿Qué datos existen? → Explorar
2. ¿Cómo se relacionan? → Linaje
3. ¿Qué significan? → Glosario
4. ¿Dónde pertenecen? → Dominios
5. ¿Quién los maneja? → Organizaciones
6. ¿Quién puede verlos? → Accesos
7. ¿Cómo se clasifican? → Metadatos
8. ¿Están sanos? → Observabilidad

---

# 🧠 Principios de Diseño

## 1. DataSource como unidad central

El modelo gira en torno a `DataSource`, que representa cualquier activo de datos:

* Bases de datos
* APIs
* Archivos
* Dashboards
* ETL
* Repositorios
* Servicios

Esto evita limitar el catálogo a tablas.

---

## 2. Separación de responsabilidades

Se diferencian claramente los conceptos:

* **Visibilidad** → quién puede verlo
* **Permisos** → qué puede hacer
* **Responsabilidad** → quién responde
* **Contribución** → quién participó
* **Metadata técnica** → detalle opcional

---

## 3. Metadata técnica desacoplada

El detalle técnico no es obligatorio ni central:

* `DataSourceStructure`
* `DataSourceField`

Esto permite:

* evitar sobrecargar la UI
* proteger información sensible
* adaptarse a activos no tabulares

---

## 4. Evolución progresiva

RL Catalog está diseñado para crecer en madurez:

* Parte simple
* Escala hacia gobierno avanzado

---

# 🧱 Modelo de Datos

## 🧩 Núcleo

### `DataSource`

Activo principal del catálogo.

Centraliza:

* metadata de negocio
* metadata técnica general
* gobernanza
* seguridad
* trazabilidad

Relaciones clave:

* Tipo (`DataSourceType`)
* Tags
* Licencia
* Visibilidad
* Organización
* Dominio
* Estructura técnica
* Adjuntos
* Permisos
* Relaciones
* Artefactos

---

### `DataSourceType`

Clasificación técnica macro:

* Database
* API
* File
* Dashboard
* ETL

Permite:

* validar metadata (`json_schema`)
* definir comportamiento

---

### `Tag`

Etiquetas libres para:

* búsqueda
* filtrado
* navegación

---

### `Licence`

Define uso del dato:

* CC
* uso interno
* restricciones

---

### `VisibilityLevel`

Política base de acceso:

* Público
* Interno
* Restringido

> No otorga permisos, solo define el marco.

---

# 🏢 Organización y Dominio

### `Organization`

Estructura organizacional jerárquica.

---

### `DataDomain`

Dominio de negocio:

* Finanzas
* RRHH
* Salud

---

### `DataSourceOrganization`

Relación DataSource ↔ Organización

Incluye:

* `relation_type`
* `is_primary`

---

### `DataSourceDomain`

Relación DataSource ↔ Dominio

---

# ⚙️ Detalle Técnico (Opcional)

### `DataSourceStructure`

Representa estructuras internas:

* tablas
* endpoints
* hojas

---

### `DataSourceField`

Nivel granular:

* columnas
* atributos

---

# 📎 Documentación

### `DataSourceAttachment`

Archivos o URLs asociados:

* PDFs
* markdown
* links

---

# 🧭 Gobernanza

### `GovernanceRole`

Roles:

* Owner
* Steward
* Custodian

---

### `DataSourceResponsibilityAssignment`

Asignación formal de responsabilidad.

Incluye:

* vigencia
* auditoría
* evidencia

---

# 🤝 Contribución

### `ContributionRole`

Roles de participación:

* Author
* Reviewer

---

### `DataSourceContribution`

Historial de contribuciones.

---

# 🔐 Permisos y Auditoría

### `DataSourcePermissionGrant`

Permisos explícitos:

* READ
* WRITE
* ADMIN

Incluye:

* estado
* vigencia
* otorgante
* evidencia

---

### `DataSourcePermissionEvent`

Historial de cambios del permiso.

---

### `DataSourceAccessEvent`

Registro de uso real:

* VIEW
* DOWNLOAD
* API_CALL

---

# 🔗 Relaciones y Linaje

### `DataSourceRelation`

Relación entre DataSources.

Incluye nuevos campos:

* `relation_type`
* `lineage_type`
* `lineage_confidence`

Permite:

* dependencias
* lineage lógico
* trazabilidad

Puede refinarse con:

* `from_structure`
* `to_structure`

---

### `Artifact`

Procesos que mueven datos:

* ETL
* pipelines
* jobs

---

### `ArtifactRelation`

Relación mediada por procesos.

---

# 🧱 Capas del Modelo

* Núcleo → DataSource
* Negocio → DataDomain
* Organización → Organization
* Técnica → Structure / Field
* Documental → Attachments
* Gobernanza → Roles
* Acceso → Permisos
* Linaje → Relaciones

---

# 🧠 Diferenciación

## vs CKAN / OpenMetadata

* No centrado en tablas
* Metadata técnica opcional
* Enfoque en gobierno
* Más liviano
* Flexible

---

# 🚀 Evolución

Incluye roadmap natural:

* Clasificación
* Calidad de datos
* Lineage a nivel campo
* Plugins de ingestión
* Service Desk (solicitudes de acceso)
* Métricas (Prometheus/Grafana)

---

# 📌 Regla de Oro

| Caso               | Modelo                    |
| ------------------ | ------------------------- |
| Activo principal   | DataSource                |
| Estructura técnica | DataSourceStructure       |
| Campo              | DataSourceField           |
| Archivo            | DataSourceAttachment      |
| Permiso            | DataSourcePermissionGrant |
| Relación           | DataSourceRelation        |
| Proceso            | Artifact                  |

---

# 📎 Referencia

Este documento consolida el modelo más reciente basado en:

* README original
* Modelo de Datos actualizado fileciteturn0file0

---

## ✅ Estado

✔ Modelo consolidado
✔ Preparado para v1
✔ Flexible para crecimiento
