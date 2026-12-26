# 🚀 Roadmap — RL Catalog Data Catalog

## 🎯 Visión

RL Catalog es una plataforma de catálogo y gobernanza de datos centrada en el activo (`DataSource`).

Su objetivo es permitir que una organización pueda descubrir, documentar, clasificar, gobernar y administrar sus activos de datos desde una única plataforma.

La evolución del producto se organiza por versiones funcionales para evitar crecimiento descontrolado del alcance y facilitar la toma de decisiones arquitectónicas.

---

# 📋 Reglas de Evolución del Roadmap

Estas reglas tienen prioridad sobre cualquier fase específica.

## Regla 1 — No agregar modelos nuevos antes de cerrar V1

No deben agregarse nuevos modelos al dominio (`core/models`) antes del cierre de la V1.

Excepciones:

* Corrección de errores del dominio existente.
* Modelos explícitamente aprobados como necesarios para completar V1.
* Casos donde exista una decisión arquitectónica formal documentada.

Ejemplos válidos:

* Corregir `DataSourcePermissionGrant`.
* Corregir `DataSourceRelation`.

Ejemplos inválidos:

* Crear nuevos módulos experimentales.
* Agregar conectores.
* Agregar monitoreo.
* Agregar telemetría.

---

## Regla 2 — No iniciar V2 antes de cerrar V1

No deben desarrollarse funcionalidades de V2 mientras existan pendientes funcionales de V1.

Se permite:

* Diseño.
* Investigación.
* Prototipos aislados.
* Documentación.

No se permite:

* Incorporar dependencias permanentes.
* Modificar el dominio para soportar funcionalidades futuras no aprobadas.

---

## Regla 3 — Todo modelo nuevo debe justificar su versión

Antes de crear un modelo nuevo debe responderse:

* ¿Pertenece a V1?
* ¿Pertenece a V2?
* ¿Pertenece a V3?

Si no puede responderse claramente, el modelo no debe implementarse.

---

## Regla 4 — El dominio tiene prioridad sobre la UI

Si existe conflicto entre:

* agregar pantallas nuevas
* cerrar correctamente el dominio

siempre debe priorizarse el dominio.

---

## Regla 5 — No crear tablas por tecnología

RL Catalog debe especializar comportamiento mediante clases y conectores.

No deben crearse modelos equivalentes a:

* PostgreSQLDatabase
* OracleDatabase
* SQLServerDatabase

La tecnología debe resolverse mediante:

```text
DataSource
        ↓
DataSourceType
        ↓
DataSourceClass
```

---

## Regla 6 — DataSource es la entidad central

Cualquier nueva funcionalidad debe justificar cómo se relaciona con:

```text
DataSource
```

Si no existe relación clara, probablemente pertenece a otro módulo.

---

## Regla 7 — ServiceDesk permanece desacoplado

ServiceDesk no forma parte del núcleo de RL Catalog.

Cualquier integración debe ser explícita.

---

# 📦 Versión 1 — Catálogo de Datos Gobernado

## Objetivo

Permitir operar un catálogo de datos institucional completamente funcional mediante gestión manual.

## Incluye

* Catálogo.
* Gobernanza.
* Permisos.
* Visibilidad.
* Clasificación.
* Lineage manual.
* Administración web.

## No incluye

* Conectores productivos.
* Metadata harvesting.
* Monitoreo.
* Telemetría.
* Observabilidad.
* ServiceDesk completo.

---

## Fase 0 — Inventario y estabilización (Completada)

### Objetivo

Comprender el estado real del proyecto.

### Estado

* [x] Inventario de modelos.
* [x] Inventario de vistas.
* [x] Inventario de formularios.
* [x] Inventario de tests.

---

## Fase 1 — Experiencia Web Base (Completada)

### Objetivo

Disponer de una experiencia funcional para navegación del catálogo.

### Estado

* [x] Site.
* [x] Navegación.
* [x] DataSources.
* [x] Dominios.
* [x] Organizaciones.
* [x] Glosarios.
* [x] Layout principal.

---

## Fase 2 — Panel Operativo (Completada)

### Objetivo

Eliminar dependencia del Django Admin.

### Estado

* [x] CRUD Dominios.
* [x] CRUD Organizaciones.
* [x] CRUD Tipos.
* [x] CRUD Visibilidad.
* [x] CRUD Glosarios.
* [x] CRUD Licencias.
* [x] CRUD Etiquetas.

---

## Fase 2.5 — Provisionamiento y Service Desk (Completada)

### Objetivo

Integrar mecanismos de solicitud de acceso y aprovisionamiento de cuentas de forma desacoplada.

### Estado

* [x] Flujo de ProvisionedAccount.
* [x] DataSourcePermissionGrant automático post-aprobación.
* [x] Compatibilidad con ticketeras externas (ServiceDesk).

---

## Fase 3 — Gobernanza y Seguridad

### Objetivo

Implementar gobierno y control de acceso.

### Ejemplos

* Owner.
* Steward.
* Custodian.
* Accesos restringidos.

### Estado

#### Visibilidad

* [x] VisibilityLevel en listados DataSource
* [x] VisibilityLevel en detalle DataSource
* [x] VisibilityLevel en API DataSource
* [x] VisibilityLevel en detalle de Organización
* [x] VisibilityLevel en detalle de DataDomain
* [x] VisibilityLevel en recursos API dependientes de DataSource
* [x] Centralización de visibilidad en core
* [x] Tests mínimos de VisibilityLevel
* [x] IOR fail-closed temporal validado por tests
* [x] IOR con relación real usuario-organización
* [x] RSI con responsables/permisos explícitos
* [x] RES con permisos explícitos/grupos

#### Responsabilidades

* [x] ResponsibilityAssignment UI.
* [x] Asignación de responsables.

#### Permisos

* [x] PermissionGrant UI.
* [x] Conceder permisos.
* [x] Revocar permisos.
* [x] Validar permisos Site.
* [x] Validar permisos API.
* [x] RSI con permisos explícitos
* [x] RES con permisos explícitos/grupos

#### Auditoría

* [x] AccessEvent automático.
* [x] PermissionEvent automático.

---

## Fase 3.5 — Sincronización de Metadatos (Completada)

### Objetivo

Permitir que RL Catalog reciba el catálogo estructural (schemas, tablas, campos) desde los conectores (Probes) de forma pasiva y eficiente.

### Estado

* [x] Arquitectura Pull (Platform no hace peticiones salientes).
* [x] Endpoints API (sync-targets, sync-metadata).
* [x] RL Catalog Sync Worker (Orquestador Go independiente).
* [x] Upsert jerárquico de DataSourceStructure y DataSourceField.

---

## Fase 4 — Relaciones y Clasificación

### Objetivo

Conectar activos y enriquecer contexto.

### Ejemplos

* Dataset A consume Dataset B.
* Dataset C deriva de Dataset D.
* Datos Personales.
* Información Crítica.

### Estado

#### Relaciones

* [x] Lineage manual.
* [x] Visualización relaciones.
* [x] Edición relaciones.

#### Clasificaciones

* [x] Classification.
* [x] ClassificationOption.
* [x] Clasificación en DataSource.
* [x] Clasificación en Fields.

---

## Fase 5 — Cierre de V1

### Objetivo

Validar que RL Catalog cumple el alcance comprometido para la versión 1.

### Estado

#### Testing

* [x] Tests Site.
* [x] Tests Panel.
* [x] Tests Seguridad.

#### Calidad

* [ ] Corrección bugs críticos.
* [ ] Validación funcional completa.
* [ ] Congelamiento dominio V1.

---

# 🎉 Hito — RL Catalog V1

RL Catalog V1 se considera completado cuando:

### Catálogo

* [ ] Completo.

### Gobernanza

* [ ] Completa.

### Permisos

* [ ] Completos.

### Clasificación

* [ ] Completa.

### Relaciones

* [ ] Completas.

### Calidad

* [ ] Validada.

---

# 📦 Versión 2 — Integración y Metadata Automática

## Objetivo

Automatizar descubrimiento e integración de metadata.

---

## Fase 6 — Dominio Extensible

### Objetivo

Permitir especialización sin romper el núcleo.

### Idea Base

```text
DataSource
        ↓
DataSourceType
        ↓
DataSourceClass
```

### Ejemplos

```text
GenericDataSourceClass
RLDataSourceClass
SQLDataSourceClass
PostgreSQLDataSourceClass
OracleDataSourceClass
```

### Estado

* [x] BaseDataSourceClass.
* [x] Resolver por DataSourceType.
* [x] GenericDataSourceClass.
* [x] RLDataSourceClass.
* [x] SQLDataSourceClass.

---

## Fase 7 — Metadata Harvesting

### Objetivo

Descubrir metadata automáticamente.

### Ejemplos

#### PostgreSQL

* Esquemas.
* Tablas.
* Vistas.
* Usuarios.

#### API

* Endpoints.
* Métodos.
* Swagger.

### Estado

* [x] RL Catalog Connector (Sync Worker & Platform API).
* [x] PostgreSQL Connector (Probe).
* [ ] Oracle Connector.
* [ ] SQL Server Connector.
* [ ] API Connector.

---

## Fase 8 — Gobernanza Avanzada

### Objetivo

Expandir el modelo organizacional.

### Ideas candidatas

* GovernanceGroup.
* GovernanceGroupMember.
* Comités DAMA.
* Flujos de aprobación.

### Estado

* [ ] Definido.
* [ ] Implementado.

---

## Fase 9 — Cierre de V2

### Estado

* [ ] Tests.
* [ ] Rendimiento.
* [ ] Hardening.
* [ ] Documentación.

---

# 🎉 Hito — RL Catalog V2

RL Catalog V2 se considera completado cuando:

* [ ] Conectores funcionales.
* [ ] Metadata harvesting funcional.
* [x] Sincronización funcional.
* [ ] Gobernanza avanzada funcional.

---

# 📦 Versión 3 — Observabilidad y Operación

## Objetivo

Agregar capacidades operativas y monitoreo.

---

## Fase 10 — Salud Operativa

### Ejemplos

* Disponibilidad.
* Estado.
* Última sincronización.

### Estado

* [ ] Definido.
* [ ] Implementado.

---

## Fase 11 — Métricas Operativas

### Ejemplos

* Tamaño.
* Crecimiento.
* Usuarios.
* Uso.

### Estado

* [ ] Definido.
* [ ] Implementado.

---

## Fase 12 — Cierre de V3

### Estado

* [ ] Tests.
* [ ] Documentación.
* [ ] Hardening.

---

# 🎉 Hito — RL Catalog V3

RL Catalog V3 se considera completado cuando:

* [ ] Salud operativa funcional.
* [ ] Métricas funcionales.
* [ ] Observabilidad funcional.
* [ ] Integraciones operativas funcionales.
