# Glosario Arquitectónico (Lenguaje Ubicuo)

Este documento define el vocabulario oficial de RL Catalog. Su propósito es garantizar un lenguaje ubicuo (Ubiquitous Language) entre desarrolladores, IA y stakeholders, eliminando ambigüedades.

## 1. Conceptos Core (Dominio de Datos)

### DataSource
- **Definición**: Representa el contenedor lógico de un activo de datos dentro del catálogo. Su granularidad es flexible según el gobierno del negocio: puede representar una tabla suelta, un esquema completo, una base de datos, o incluso un motor completo dentro de un servidor.
- **Responsabilidad**: Actuar como nodo principal del catálogo y linaje.
- **Qué NO significa**: No es un servidor físico, no es una IP, no es un connection string. No debe confundirse con la infraestructura (`TechnicalAsset`).
- **Estado**: Vigente.

### DataSourceType
- **Definición**: Clasificación que determina la naturaleza lógica de un `DataSource` (ej. `postgresql`, `rest_service`, `powerbi`).
- **Responsabilidad**: Vincular un `DataSource` con el `Handler` correcto que dictará sus reglas de metadata.
- **Estado**: Vigente.

### Metadata
- **Definición**: Información estructural en formato JSON (JSON Schema dependiente del tipo) que define la identidad lógica del `DataSource`.
- **Responsabilidad**: Almacenar propiedades intrínsecas (ej. `database_name`, `schema_default`, `auth_strategy`).
- **Qué NO significa**: No almacena parámetros de red (`host`, `puerto`, `IPs`, `URLs base`, credenciales secretas).
- **Estado**: Vigente.

## 2. Conceptos de Infraestructura

### TechnicalAsset
- **Definición**: Un recurso tecnológico físico, virtual o de red (ej. un Servidor Linux, un Cluster Kubernetes, un Bucket S3 raíz, una URL de API Gateway).
- **Responsabilidad**: Agrupar la infraestructura técnica donde residen uno o más `DataSources`. Posee red, puertos e IPs.
- **Qué NO significa**: No es la base de datos lógica ni el catálogo en sí.
- **Estado**: Vigente (Modelado).

### DataSourceLocation
- **Definición**: La relación que vincula un `DataSource` (lógico) con un `TechnicalAsset` (físico).
- **Responsabilidad**: Indicar **dónde** y **cómo** (ej. a través de qué puerto o path específico) vive el activo.
- **Estado**: Vigente (Modelado).

## 3. Estructuras e Inventario

### Inventory
- **Definición**: Representación lógica del conjunto completo de elementos internos que pertenecen a un `DataSource`. No se limita a SQL (esquemas, tablas, columnas), puede abarcar colecciones, endpoints, o estructuras jerárquicas genéricas.
- **Responsabilidad**: Proveer el detalle granular del catálogo.
- **Estado**: Vigente (Conceptualizado).

### DataSourceStructure
- **Definición**: Un contenedor interno de un `DataSource` (ej. una Tabla en PostgreSQL, una Colección en MongoDB, un Endpoint en una API REST).
- **Responsabilidad**: Agrupar campos para su documentación y perfilado.
- **Estado**: Vigente.

### DataSourceField
- **Definición**: La unidad atómica de datos dentro de una estructura (ej. una Columna, un atributo JSON).
- **Responsabilidad**: Almacenar tipo de dato, descripción y metadata de nivel de columna.
- **Estado**: Vigente.

## 4. Arquitectura de Handlers (Comportamiento)

### Handler
- **Definición**: Clase de dominio (Python) sin estado que encapsula las reglas, validaciones y (a futuro) la sincronización de un `DataSourceType` específico.
- **Responsabilidad**: Dictar cómo se valida la `metadata` y cómo se estructuran las capabilities de un activo.
- **Estado**: Vigente (V1).

### Registry
- **Definición**: El componente Singleton (Factory) estático en memoria que asocia cada `DataSourceType.code` con una instancia única de su `Handler`.
- **Estado**: Vigente.

### Capability
- **Definición**: Una declaración explícita de lo que un `Handler` soporta (ej. soporta importación de tablas, soporta queries, soporta webhooks).
- **Estado**: Pendiente (Cierre V1).

## 5. Operaciones de Red y Automatización (V2)

### Discovery
- **Definición**: El proceso automático de inspeccionar un `TechnicalAsset` o `DataSource` para encontrar nuevas estructuras o campos (tablas, columnas) sin intervención manual.
- **Estado**: Futuro (V2).

### Synchronization
- **Definición**: El proceso periódico o bajo demanda de extraer metadatos actualizados desde la fuente física usando conectores y aplicarlos al catálogo.
- **Estado**: Futuro (V2).

### Connector
- **Definición**: Una biblioteca externa o adaptador de red (ej. `psycopg2`, `cx_Oracle`) utilizado por un `Handler` durante la sincronización para comunicarse con la fuente.
- **Estado**: Futuro (V2).

## 6. Consumidores y Ecosistema Ampliado

### Artifact
- **Definición**: Un consumidor o productor de datos que se modela en RL Catalog para dibujar el linaje. Actúa como el proceso de transformación o visualización.
- **Responsabilidad**: Conectar múltiples `DataSources` (inputs -> Artifact -> outputs).
- **Ejemplos**: Un DAG de Airflow, un job de dbt, un script de Python.
- **Estado**: Vigente.

### Service (Terminología Restringida)
- **Definición**: El uso de la palabra "Service" aislada es ambiguo. En el contexto del catálogo lógico, se debe usar siempre con un prefijo explícito (ej. `RestService`, `GraphQLService`, `SoapService`) para modelar una API consumible como un `DataSource`.
- **Relacionado con**: `RestServiceDataSourceHandler`.
- **Qué NO significa**: No usar la palabra aislada para evitar confusión con demonios de sistema operativo (ej. servicio postgres).
- **Estado**: Vigente (Uso restringido).

### Dashboard
- **Definición**: Un activo visual (PowerBI, Tableau) modelado como `DataSource` de lectura, que consume otros `DataSources`.
- **Estado**: Pendiente de Handler específico.

### Pipeline
- **Definición**: Un flujo de datos ETL/ELT/DAG. 
- **Decisión Arquitectónica**: Un Pipeline mueve, transforma o entrega datos, pero no los almacena directamente. Por lo tanto, **un Pipeline DEBE modelarse siempre como un `Artifact`**, nunca como un `DataSource`. 
- **Estado**: Vigente.
- **Inconsistencia Pendiente**: La idea de un `PipelineDataSourceHandler` es **incorrecta**. Cualquier mención a `pipelines` en el backlog de DataSourceHandlers debe ser eliminada en futuras revisiones.

### Data Lake / Database
- **Definición**: Agrupaciones conceptuales de tipos de `DataSource`. Bases de datos relacionales vs. almacenamientos distribuidos.
- **Relacionado con**: Futura jerarquía intermedia (`DatabaseDataSourceHandler`, `ObjectStorageDataSourceHandler`).
- **Estado**: Pendiente.
