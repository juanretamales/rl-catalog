# Domain Model

## Visión general

RL Catalog es una plataforma de catálogo y gobernanza de datos.

El modelo de dominio principal está implementado en la aplicación `core`, con modelos separados por archivo dentro de:

```text
core/models/
```

La entidad central del sistema es `DataSource`.

Todas las demás entidades existen para clasificar, describir, relacionar, gobernar, documentar o controlar el acceso a los activos de datos.

---

## Entidad central

### DataSource

Representa un activo de datos registrado en RL Catalog.

Ejemplos:

* Base de datos
* API
* Dashboard
* Archivo
* ETL
* Repositorio
* Servicio externo

Relaciones principales:

* `DataSourceType`
* `Tag`
* `Licence`
* `VisibilityLevel`
* `Organization`
* `DataDomain`
* `DataSourceStructure`
* `DataSourceAttachment`
* `DataSourceRelation`
* `Artifact`

```mermaid
flowchart TD

DataSourceType --> DataSource
Licence --> DataSource
VisibilityLevel --> DataSource
Tag --> DataSource
Organization --> DataSource
DataDomain --> DataSource
```

---

## Clasificación base

### DataSourceType

Define el tipo técnico o funcional de un activo.

Soporta jerarquía mediante relación padre-hijo.

Ejemplos:

* Database
* PostgreSQL
* Oracle
* API
* Dashboard
* File

### Tag

Etiqueta libre para búsqueda, filtrado y navegación.

### Licence

Define condiciones de uso del activo.

### VisibilityLevel

Define el nivel de visibilidad base del activo.

No reemplaza permisos explícitos.

---

## Organización y dominio

### Organization

Representa una unidad organizacional.

Soporta jerarquía mediante relación padre-hijo.

### DataDomain

Representa un dominio temático o de negocio.

Soporta jerarquía mediante relación padre-hijo.

### DataSourceOrganization

Relaciona un `DataSource` con una `Organization`.

Permite indicar responsabilidad organizacional sobre activos.

### DataSourceDomain

Relaciona un `DataSource` con un `DataDomain`.

Permite clasificar activos por dominio de negocio.

---

## Metadata técnica

### DataSourceStructure

Representa una estructura interna de un activo.

Ejemplos:

* Tabla
* Vista
* Endpoint
* Hoja
* Colección

Pertenece a un `DataSource` y puede tener jerarquía interna.

### DataSourceField

Representa un campo dentro de una estructura.

Ejemplos:

* Columna
* Atributo
* Campo JSON

Pertenece a un `DataSourceStructure`.

```mermaid
flowchart TD

DataSource --> DataSourceStructure
DataSourceStructure --> DataSourceStructure
DataSourceStructure --> DataSourceField
```

---

## Gobernanza

### GovernanceRole

Define roles de responsabilidad sobre activos.

Ejemplos:

* Owner
* Steward
* Custodian

### DataSourceResponsibilityAssignment

Asigna formalmente un usuario y un rol de gobernanza a un `DataSource`.

Permite mantener trazabilidad de responsabilidades, vigencia y evidencia.

---

## Contribución

### ContributionRole

Define roles de contribución.

Ejemplos:

* Author
* Reviewer
* Maintainer

### DataSourceContribution

Registra contribuciones de usuarios sobre activos.

No representa necesariamente propiedad ni permiso.

---

## Permisos y auditoría de acceso

### DataSourcePermissionGrant

Representa un permiso explícito sobre un `DataSource`.

Relaciona:

* Activo
* Usuario sujeto del permiso
* Nivel de permiso
* Estado
* Evidencia
* Vigencia

### DataSourcePermissionEvent

Registra eventos o cambios asociados a un permiso.

### DataSourceAccessEvent

Registra eventos de uso o acceso sobre un activo.

Ejemplos:

* Visualización
* Descarga
* Consulta
* Uso vía API

```mermaid
flowchart TD

DataSource --> DataSourcePermissionGrant
DataSourcePermissionGrant --> DataSourcePermissionEvent
DataSourcePermissionGrant --> DataSourceAccessEvent
```

---

## Documentación

### DataSourceAttachment

Representa archivos, enlaces o evidencias asociadas a un `DataSource`.

Puede usarse para documentación, respaldo o evidencia de decisiones.

### PublicShareLink

Representa enlaces públicos o compartibles generados desde la plataforma.

---

## Relaciones y linaje

### DataSourceRelation

Relaciona un `DataSource` con otro `DataSource`.

Puede usarse para representar dependencias, derivaciones o linaje.

Opcionalmente puede refinar la relación a nivel de `DataSourceStructure`.

### Artifact

Representa un proceso, sistema, job o componente que consume o produce activos.

Ejemplos:

* ETL
* Pipeline
* Script
* Reporte
* Servicio
* Job programado

Tiene relaciones de entrada y salida con `DataSource`.

### ArtifactRelation

Representa una relación de linaje mediada por un `Artifact`.

```mermaid
flowchart LR

InputDataSource[DataSource entrada] --> Artifact
Artifact --> OutputDataSource[DataSource salida]
```

---

## Clasificación avanzada

### Classification

Define una clasificación configurable.

### ClassificationOption

Define opciones posibles para una clasificación.

### DataSourceClassification

Asocia un `DataSource` con una opción de clasificación.

Ejemplos de uso:

* Sensibilidad
* Criticidad
* PII
* Nivel de madurez
* Calidad

---

## Glosario

### Glossary

Agrupa términos de negocio relacionados con dominios u organizaciones.

### GlossaryTerm

Representa un término dentro de un glosario.

Soporta jerarquía mediante relación padre-hijo.

---

## Usuario

### User

Modelo de usuario personalizado de RL Catalog.

Puede representar usuarios con login habilitado o usuarios de referencia para trazabilidad.

---

## Principios del modelo

* `DataSource` es la entidad central.
* El detalle técnico es opcional y se modela mediante `DataSourceStructure` y `DataSourceField`.
* La gobernanza se modela separada de los permisos.
* La visibilidad no equivale a permiso explícito.
* Las relaciones y artefactos permiten construir linaje.
* Las clasificaciones son extensibles y no deben mezclarse con tipos técnicos.
* Las organizaciones representan responsabilidad institucional.
* Los dominios representan clasificación temática.

---

## Infraestructura Técnica

### TechnicalAsset
Representa un recurso tecnológico físico, virtual o administrado (servidor, VM, contenedor, cluster). Gestiona la superficie técnica, incluyendo direcciones IP y puertos (ej. `TechnicalAssetPort`).

### DataSourceLocation
Representa el vínculo o punto de anclaje entre un `DataSource` y un `TechnicalAsset`. Define dónde vive o por dónde transita un activo de datos, incluyendo qué puerto del activo técnico utiliza. El detalle de ubicación, host y puerto **nunca** debe mezclarse con la `metadata` interna del `DataSource`.
