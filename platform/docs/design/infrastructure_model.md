# Propuesta de Diseño: Modelo de Infraestructura

**Fecha:** 2026-06-29
**Estado:** Propuesta Inicial

---

## 1. Diagnóstico del Estado Actual

Actualmente, RL Catalog modela a la perfección "qué datos existen" a través del modelo `DataSource` y su tipificación (`DataSourceType`). Sin embargo, carece de un modelo de dominio para representar "dónde residen o se ejecutan físicamente" esos datos. 

La información técnica sobre servidores, endpoints o ambientes solo puede guardarse de manera desestructurada en el campo `metadata` del `DataSource`. Esto genera:
- Imposibilidad de saber qué DataSources corren en un mismo servidor.
- Duplicación de configuración (múltiples bases de datos en un mismo host deben repetir la IP).
- Dificultad para modelar linaje de infraestructura (análisis de impacto si cae un nodo de Kubernetes o una región de AWS).
- Falta de trazabilidad en el ciclo de vida del dato (despliegues de DEV a PROD).

---

## 2. Modelos Propuestos

Se proponen cuatro modelos independientes bajo el paradigma de "separación entre activo lógico e infraestructura física", usando un patrón de "Link" para conectar el `DataSource` con el mundo físico.

1. **`InfrastructureEnvironment`**: Representa el ciclo de vida o ambiente de ejecución (Ej: DEV, QA, PROD, DR).
2. **`InfrastructureProvider`**: Representa el proveedor de la infraestructura (Ej: AWS, Azure, On-Premise, Desktop).
3. **`InfrastructureAsset`**: Representa el recurso físico o virtual subyacente (Ej: Servidor, Máquina Virtual, Clúster Kubernetes, Bucket S3).
4. **`DataSourceInfrastructureLink`**: La tabla intermedia o "enlace de despliegue" que conecta un DataSource (activo lógico) con un InfrastructureAsset, determinando en qué ambiente y con qué rol se ejecuta.

---

## 3. Tabla de Campos por Modelo

### `InfrastructureEnvironment`
Propósito: Estandarizar los ambientes transversales de la organización.

| Campo | Tipo Django | Obligatorio | Notas |
|-------|-------------|-------------|-------|
| `code` | `SlugField` | Sí | `dev`, `qa`, `prod`, `dr` |
| `name` | `CharField` | Sí | Desarrollo, Calidad, Producción |
| `description` | `TextField` | No | |
| `color` | `CharField` | No | Hex code para tags en UI |
| `sort_order` | `IntegerField` | Sí | Para ordenar en UI (0=DEV, 1=QA...) |

### `InfrastructureProvider`
Propósito: Normalizar los proveedores tecnológicos.

| Campo | Tipo Django | Obligatorio | Notas |
|-------|-------------|-------------|-------|
| `code` | `SlugField` | Sí | `aws`, `azure`, `on-premise` |
| `name` | `CharField` | Sí | Amazon Web Services, On-Premise |
| `description` | `TextField` | No | |

### `InfrastructureAsset`
Propósito: El inventario macro de recursos físicos, virtuales o administrados.

| Campo | Tipo Django | Obligatorio | Notas |
|-------|-------------|-------------|-------|
| `code` | `CharField` | Sí | ID único (ej: `i-0abcd1234`, `SRV-DB-01`) |
| `name` | `CharField` | Sí | Nombre humano |
| `asset_type` | `CharField` | Sí | Opciones: `PHYSICAL_SERVER`, `VIRTUAL_MACHINE`, `CLUSTER`, `CONTAINER`, `CLOUD_SERVICE`, `STORAGE`, `NETWORK` |
| `provider` | `ForeignKey` | Sí | Relación a `InfrastructureProvider` |
| `parent` | `ForeignKey` | No | Relación a sí mismo (ej. Pod -> Clúster, VM -> Host) |
| `location` | `CharField` | No | Región cloud (`us-east-1`) o DataCenter |
| `metadata` | `JSONField` | No | Configuración genérica, IPs, tags cloud |
| `status` | `CharField` | Sí | `ACTIVE`, `MAINTENANCE`, `DECOMMISSIONED` |

### `DataSourceInfrastructureLink`
Propósito: Conectar el catálogo de datos con el inventario de infraestructura.

| Campo | Tipo Django | Obligatorio | Notas |
|-------|-------------|-------------|-------|
| `datasource` | `ForeignKey` | Sí | Relación a `DataSource` |
| `infrastructure_asset` | `ForeignKey` | Sí | Relación a `InfrastructureAsset` |
| `environment` | `ForeignKey` | Sí | Relación a `InfrastructureEnvironment` |
| `role` | `CharField` | Sí | `PRIMARY`, `REPLICA`, `BACKUP`, `DR`, `CACHE` |
| `status` | `CharField` | Sí | `ACTIVE`, `INACTIVE`, `MIGRATING` |
| `connection_metadata` | `JSONField` | No | Endpoints específicos, puertos, schemas, connection strings del despliegue |

---

## 4. Relaciones entre Modelos (Diagrama)

```mermaid
erDiagram
    DataSource ||--o{ DataSourceInfrastructureLink : "has deployments"
    InfrastructureEnvironment ||--o{ DataSourceInfrastructureLink : "categorizes"
    InfrastructureProvider ||--o{ InfrastructureAsset : "provides"
    
    InfrastructureAsset ||--o{ InfrastructureAsset : "parent/child (e.g. Cluster -> Node)"
    InfrastructureAsset ||--o{ DataSourceInfrastructureLink : "hosts"

    DataSource {
        string code
        string name
        json metadata
    }
    
    InfrastructureEnvironment {
        string code
        string name
    }
    
    InfrastructureProvider {
        string code
        string name
    }
    
    InfrastructureAsset {
        string code
        string asset_type
        string location
        string status
    }
    
    DataSourceInfrastructureLink {
        string role
        string status
        json connection_metadata
    }
```

---

## 5. Ejemplos de Uso y Validación de Escenarios

1. **PostgreSQL instalado en un PC de escritorio**
   - **Provider:** On-Premise
   - **Asset:** "PC Juan" (PHYSICAL_SERVER)
   - **Link:** DataSource "Base Ventas" -> "PC Juan" | Env: `DEV` | Role: `PRIMARY`

2. **PostgreSQL en Azure / AWS RDS**
   - **Provider:** Azure / AWS
   - **Asset:** "rds-prod-ventas" (CLOUD_SERVICE) | Location: `us-east-1`
   - **Link:** DataSource "Base Ventas" -> "rds-prod-ventas" | Env: `PROD` | Role: `PRIMARY`

3. **DataSource desplegado en DEV y PROD**
   - **Link 1:** DataSource "Catálogo Productos" -> Asset "SRV-DEV" | Env: `DEV`
   - **Link 2:** DataSource "Catálogo Productos" -> Asset "SRV-PROD" | Env: `PROD`
   *(Esto evita duplicar el DataSource lógico, unificando la gobernanza, y derivando solo los endpoints técnicos)*

4. **DataSource con réplica o contingencia**
   - **Link 1:** DataSource "DB Core" -> Asset "Cluster Principal" | Env: `PROD` | Role: `PRIMARY`
   - **Link 2:** DataSource "DB Core" -> Asset "Cluster Backup" | Env: `DR` | Role: `REPLICA`

5. **Kubernetes / Docker Compose**
   - **Asset Padre:** "K8s Cluster Prod" (CLUSTER)
   - **Asset Hijo:** "Namespace Analytics" (CONTAINER, parent="K8s Cluster Prod")
   - **Link:** DataSource "Microservicio API" -> "Namespace Analytics" | Env: `PROD`

---

## 6. Riesgos

1. **Sincronización:** Los activos cloud cambian dinámicamente. Sin auto-descubrimiento, el catálogo podría quedar obsoleto rápidamente si se modela cada IP o contenedor efímero.
2. **Complejidad de Interfaz:** Mostrar múltiples "despliegues" para un mismo DataSource requiere rediseñar ligeramente el UI de RL Catalog para que los ingenieros entiendan que están viendo 1 activo con N implementaciones.
3. **Frontera Difusa:** Es fácil caer en la tentación de convertir RL Catalog en un CMDB (Configuration Management Database) completo.

---

## 7. Decisiones Pendientes

1. **Granularidad del Asset:** ¿Deberíamos permitir registrar *cualquier* activo físico, o solo aquellos que hospedan datos (excluyendo switches, routers, firewalls)?
2. **Integración con Artifacts:** ¿Los `Artifact` (Ej: un job de ETL en Airflow) también deberían tener un `ArtifactInfrastructureLink` para saber dónde se ejecutan?
3. **Manejo de Credenciales:** En el futuro, ¿las credenciales de conexión irán en el `connection_metadata` del Link, o se usarán integraciones con Vault?

---

## 8. Recomendación Final

Se recomienda **aprobar y priorizar esta arquitectura tipo "Link"**. 
Separar el concepto lógico (`DataSource`) del despliegue físico (`InfrastructureAsset`) a través del `DataSourceInfrastructureLink` es el patrón más robusto. Permite mantener a RL Catalog como un catálogo de negocio centralizado, a la vez que habilita la trazabilidad DataOps moderna (multicloud, migraciones, réplicas, ambientes) sin contaminar los modelos base.

Además, el uso de jerarquía en `InfrastructureAsset` soluciona elegantemente arquitecturas complejas (Clusters, Kubernetes) sin requerir tablas especializadas por tecnología.
