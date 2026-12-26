# Diseño: Modelo de TechnicalAsset orientado a Gobierno de Datos

**Fecha:** 2026-06-29
**Estado:** Propuesta de Diseño Definitiva

---

## 1. Diagnóstico del Cambio Conceptual

El diseño previo basado en infraestructura general (`InfrastructureAsset`) corría el riesgo de desviar el propósito de RL Catalog, transformándolo en una CMDB (Configuration Management Database) tradicional. Esto habría generado ruido, obligando a sincronizar miles de recursos (switches, firewalls, PCs de empleados) que no aportan valor al gobierno de datos.

El nuevo enfoque pivota hacia el concepto de **TechnicalAsset**. Se abandona la idea de inventariar toda la empresa y se adopta una óptica puramente de **Data Governance**: solo nos importan los recursos tecnológicos que tienen un impacto directo en el ciclo de vida, disponibilidad, seguridad o procesamiento de los activos de datos.

---

## 2. Justificación de TechnicalAsset

Renombrar y reconceptualizar a `TechnicalAsset` establece un límite claro. Un activo técnico no es cualquier fierro en un rack; es una pieza clave de la arquitectura de datos.

**Beneficios:**
- **Foco:** El catálogo se mantiene limpio y orientado al negocio y los datos.
- **Jerarquía tipificada:** Permite clasificar no solo "servidores", sino servicios lógicos críticos como un `S3 Bucket`, un `Namespace` de Kubernetes o un `API Gateway`.
- **Despliegue semántico:** Se entiende que un `DataSource` (ej. una tabla maestra) se despliega sobre un `TechnicalAsset` (ej. AWS RDS), formando una dependencia técnica vital para el linaje.

---

## 3. Criterio de Inclusión y Exclusión

**Regla de Oro:** Un `TechnicalAsset` solo debe registrarse en RL Catalog si cumple al menos UNA de las siguientes condiciones:
1. Aloja directamente un `DataSource`.
2. Ejecuta un proceso o `Artifact` que consume, transforma o publica datos.
3. Expone un DataSource o API de datos.
4. Protege o controla el acceso a un DataSource.
5. Es necesario para análisis de impacto, continuidad, auditoría o linaje.
6. Representa una dependencia técnica relevante para el gobierno del dato.

**Criterio de Exclusión:** Si un recurso es puramente de red corporativa (switch de piso), hardware de ofimática (laptop de ventas), o infraestructura que no interactúa con el ecosistema de datos, **no debe modelarse**.

---

## 4. Decisión sobre InfrastructureProvider (Alternativa A vs B)

**Decisión Recomendada: Alternativa B (Eliminar `InfrastructureProvider` como modelo separado).**

**Justificación:** 
Un proveedor de nube (AWS, Azure) o un Datacenter On-Premise no es estructuralmente distinto del resto de la topología; simplemente es el **nodo raíz** de la jerarquía. 
Tener un modelo separado (`InfrastructureProvider`) nos obligaría a relacionar cada asset con el proveedor, rompiendo la elegancia de la estructura en árbol. 
Al usar `TechnicalAssetType`, podemos definir un tipo `"Cloud Provider"` o `"Cloud Tenant"`. Así, un `TechnicalAsset` llamado "AWS" puede ser padre de "AWS Data Account 1234", que a su vez es padre de "VPC Analytics", y este padre de "RDS Postgres". Esto ofrece flexibilidad infinita sin agregar tablas redundantes.

---

## 5. Modelos Recomendados y Campos Propuestos

### A. `TechnicalAssetType`
Tipifica los recursos tecnológicos de forma jerárquica y extensible.

| Campo | Notas |
|-------|-------|
| `parent` | `ForeignKey(self)`. Permite construir taxonomías (ej. Cloud > AWS Account). |
| `code` | `SlugField`. Único (ej. `aws-rds`, `kubernetes-namespace`). |
| `name` | Nombre visible (ej. "Amazon RDS", "Namespace de Kubernetes"). |
| `description` | Uso esperado en la arquitectura de datos. |
| `icon` | Para representación visual en el grafo de linaje. |
| `sort_order` | `IntegerField`. |
| `is_active` | `BooleanField`. |
| `metadata_schema` | `JSONField`. (Opcional). Esquema JSONSchema para validar la metadata de los assets de este tipo. |

### B. `TechnicalAsset`
El recurso tecnológico concreto.

| Campo | Notas |
|-------|-------|
| `parent` | `ForeignKey(self)`. Topología real (Cluster > Nodo > Contenedor). |
| `technical_asset_type` | `ForeignKey`. El tipo técnico. |
| `code` | ID interno de RL Catalog. |
| `external_id` | ARN, Resource ID, UUID de VMware (crítico para sync). |
| `name` | Nombre humano (ej. "Cluster Analytics PROD"). |
| `description` | Descripción del uso. |
| `status` / `lifecycle_status` | `ACTIVE`, `MAINTENANCE`, `DECOMMISSIONED`. |
| `criticality` | (Opcional) Nivel de criticidad para análisis de impacto. |
| `managed_by` | `MANUAL`, `TERRAFORM`, `AGENT`, etc. |
| `source` | Origen del dato si fue auto-descubierto. |
| `last_seen_at` | Para garbage collection de infraestructura efímera. |
| `metadata` | `JSONField`. Tags cloud, IPs estáticas, versiones de OS. **NO SECRETOS**. |
| *Auditoría* | `created_by`, `updated_by`, `created_at`, `updated_at`. |

### C. `DeploymentEnvironment`
Reemplaza a `InfrastructureEnvironment`. Ambientes configurables de ejecución.

| Campo | Notas |
|-------|-------|
| `code` | `dev`, `prod`, `qa`, `sandbox`. |
| `name` | Nombre visible. |
| `description` | |
| `sort_order` | `0` = DEV, `100` = PROD. |
| `color` | Color de badge para UI. |
| `is_active` | `BooleanField`. |

### D. `DataSourceDeployment`
La intersección entre el mundo lógico (`DataSource`) y el físico (`TechnicalAsset`).

| Campo | Notas |
|-------|-------|
| `datasource` | `ForeignKey`. |
| `technical_asset` | `ForeignKey`. |
| `environment` | `ForeignKey(DeploymentEnvironment)`. |
| `role` | `PRIMARY`, `REPLICA`, `BACKUP`, `DR`, `CACHE`. |
| `status` | `ACTIVE`, `INACTIVE`, `MIGRATING`. |
| `is_primary` | `BooleanField`. Indica si es el endpoint por defecto para este ambiente. |
| `deployed_at` | Histórico: cuándo comenzó. |
| `decommissioned_at` | Histórico: cuándo terminó. |
| `deployment_metadata` | `JSONField`. Connection strings (sin contraseñas), bases, esquemas físicos, puertos. |
| *Auditoría* | `created_by`, `updated_by`, `created_at`, `updated_at`. |

---

## 6. Seguridad (Regla Crítica)

Tanto el campo `metadata` (`TechnicalAsset`) como `deployment_metadata` (`DataSourceDeployment`) tienen estrictamente prohibido almacenar material criptográfico o credenciales. 
**ESTÁ PROHIBIDO GUARDAR:**
- Passwords
- Tokens o API Keys
- Private Keys
- Connection strings que incluyan secretos.

Deben guardar exclusivamente referencias técnicas públicas, topologías, puertos, FQDNs, identificadores cloud o configuraciones insensibles. RL Catalog delega el manejo de secretos a bóvedas como HashiCorp Vault o AWS Secrets Manager.

---

## 7. Ejemplos de Escenarios Validados

1. **PostgreSQL en PC de escritorio:** 
   - `Asset`: "PC Desarrollador" (`Type`: Desktop Server).
   - `Deployment`: DS(Ventas) -> PC Desarrollador | `Env`: DEV | `Role`: PRIMARY.
2. **PostgreSQL en AWS RDS:**
   - `Asset Padre`: "AWS Cuenta 1234" -> `Asset Hijo`: "rds-prod-ventas" (`Type`: Amazon RDS).
   - `Deployment`: DS(Ventas) -> "rds-prod-ventas" | `Env`: PROD.
3. **DataSource con DEV, QA y PROD:**
   - El mismo `DataSource` lógico tiene 3 `DataSourceDeployment` distintos, cada uno apuntando a un `TechnicalAsset` diferente y con el `DeploymentEnvironment` correspondiente.
4. **API detrás de API Gateway:**
   - `Asset`: "AWS API Gateway" (`Type`: Network / API Gateway).
   - `Deployment`: DS(API Clientes) -> "AWS API Gateway" | `Env`: PROD.
5. **Servicio externo SaaS que provee datos:**
   - `Asset`: "Salesforce Cloud" (`Type`: External Service / SaaS).
   - `Deployment`: DS(Contactos) -> "Salesforce Cloud" | `Env`: PROD.

---

## 8. Riesgos y Decisiones Pendientes

### Riesgos
1. **Modelado Excesivo:** Que los usuarios comiencen a crear assets como si fuera una CMDB ignorando los Criterios de Inclusión.
2. **Ciclo de Vida Efímero:** En Kubernetes, los Pods mueren constantemente. Se debe documentar que el `TechnicalAsset` a mapear es el *Namespace* o el *Service*, no el Pod.

### Decisiones Pendientes
1. **Artifact Deployments:** Decidir si en el futuro cercano se creará `ArtifactDeployment` usando el mismo patrón para procesos ETL/Pipelines.
2. **Validación de Metadata:** Definir si la validación del `metadata_schema` de `TechnicalAssetType` será síncrona al guardar o asíncrona mediante chequeos de integridad.

---

## 9. Diagrama de Relaciones (Mermaid)

```mermaid
erDiagram
    TechnicalAssetType ||--o{ TechnicalAssetType : "parent type"
    TechnicalAssetType ||--o{ TechnicalAsset : "classifies"
    
    TechnicalAsset ||--o{ TechnicalAsset : "parent asset (topology)"
    TechnicalAsset ||--o{ DataSourceDeployment : "hosts/exposes"
    
    DataSource ||--o{ DataSourceDeployment : "has deployments"
    DeploymentEnvironment ||--o{ DataSourceDeployment : "categorizes"

    TechnicalAssetType {
        string code
        string name
        json metadata_schema
    }

    TechnicalAsset {
        string code
        string external_id
        string name
        string status
        string managed_by
        datetime last_seen_at
        json metadata "NO SECRETS"
    }

    DeploymentEnvironment {
        string code
        string name
        int sort_order
    }

    DataSourceDeployment {
        string role
        string status
        boolean is_primary
        datetime deployed_at
        datetime decommissioned_at
        json deployment_metadata "NO SECRETS"
    }
```

---

## 10. Recomendación Final para Implementación

El modelo **TechnicalAsset orientado a Gobierno de Datos** resuelve de manera elegante y enfocada la necesidad técnica sin inflar la plataforma. Al adoptar la **Alternativa B** (eliminar Provider) y forzar la exclusión de secretos, se blinda la arquitectura contra problemas de seguridad y mantenimiento. 

**Próximos pasos (cuando se decida codificar):** 
1. Implementar los 4 modelos en `core/models/`.
2. Crear un validador en el `clean()` de `DataSourceDeployment` que alerte si detecta patrones de passwords en el JSON.
3. Asegurar que las vistas y serializers expongan el linaje desde el DataSource bajando hasta la topología del Asset (ej: DataSource -> RDS -> VPC -> AWS Account).
