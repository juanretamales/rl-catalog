# Diseño de Arquitectura: DataSource Handlers

## 1. Diagnóstico del Problema
RL Catalog centraliza activos lógicos de datos en el modelo `DataSource`. Sin embargo, la naturaleza de un `DataSource` varía drásticamente (e.g., PostgreSQL, API REST, CSV, Dashboard). Actualmente, si se intenta manejar la especificidad técnica dentro del modelo `DataSource` o mediante modelos separados, se corre el riesgo de generar acoplamiento extremo o fragmentar el catálogo. Se necesita un mecanismo para especializar el comportamiento según el `DataSourceType` sin alterar la unicidad del modelo `DataSource` de cara al usuario, API y portal.

## 2. Propuesta de Arquitectura
Se propone implementar un patrón **Strategy/Registry** mediante **DataSource Handlers**. 
- **`DataSource`**: Entidad lógica (único modelo de base de datos).
- **`DataSourceHandler`**: Clase Python (dominio puro) que encapsula la lógica específica para un tipo particular de dato.
- **Ubicación**: Los handlers deben residir en `core/datasource_handlers/`. Esta ubicación mantiene la lógica de dominio centralizada y disponible para `api`, `panel` y `portal`.
  - `core/datasource_handlers/base.py` (Contrato)
  - `core/datasource_handlers/registry.py` (Factory)
  - `core/datasource_handlers/types/` (Implementaciones: postgres.py, api.py, etc.)

## 3. Contrato Base y Arquitectura Evolutiva (V1 vs V2)

La arquitectura de handlers evoluciona en dos fases claras.

### 3.1. Alcance V1 (Validación e Importación Asistida)
En V1, los handlers son declarativos y pasivos respecto a la red. No requieren conectividad real.
Responsabilidades:
- `validate_metadata` / `normalize_metadata`: Garantizar integridad de metadata.
- `import_inventory` (o conceptualmente equivalente): Dejar la base para que un usuario pueda importar esquemas de forma manual/asistida (ej. subiendo un JSON/DDL o llenando un formulario con la estructura) sin requerir sincronización automática de red.
- `capabilities`: Declarar de qué es capaz el handler (qué tipos de metadata o estructuras soporta).

### 3.2. Alcance V2 (Sincronización y Conectividad Activa)
En V2, los handlers (o conectores delegados) asumen un rol activo en la red.
Responsabilidades:
- `synchronize`: Sincronización automática periódica o bajo demanda.
- `discovery`: Descubrimiento automático de estructuras, tablas y campos.
- `healthcheck` / `monitoreo`: Verificación de disponibilidad del endpoint.
- `conectores reales`: Integración con bibliotecas (psycopg2, cx_Oracle, requests) usando las credenciales de `TechnicalAsset`.

### 3.3. Jerarquía Base Deseada (Objetivo Arquitectónico)
Para soportar esta evolución sin duplicar lógica, se define la siguiente jerarquía objetivo (actualmente en refactorización):
- `BaseDataSourceHandler`
  - `DatabaseDataSourceHandler` (heredan: PostgreSQL, Oracle, MySQL, etc.)
  - `RestServiceDataSourceHandler` (API externas, Webhooks)
  - `ObjectStorageDataSourceHandler` (Athena, Glue, S3, HDFS)
  - `ApplicationDataSourceHandler` (Salesforce, SAP, etc.)
  - `BIAssetDataSourceHandler` (PowerBI, Tableau)

*Nota: Por ahora, esta es la arquitectura objetivo. Cualquier implementación de código hacia esta jerarquía o hacia `import_inventory` debe validarse antes de ejecutarse masivamente.*

### Contrato Obligatorio V1 Actual
```python
class BaseDataSourceHandler:
    @classmethod
    def get_type_codes(cls) -> list[str]:
        """Devuelve los códigos de DataSourceType soportados."""
        pass

    def get_metadata_schema(self) -> dict:
        """JSON Schema estricto para validar DataSource.metadata."""
        pass

    def get_default_metadata(self) -> dict:
        """Valores por defecto para instanciación."""
        pass

    def validate_metadata(self, metadata: dict) -> dict:
        """Valida y limpia metadata contra el schema."""
        pass

    def normalize_metadata(self, metadata: dict) -> dict:
        """Aplica migraciones o formatea metadata para guardar."""
        pass

    def get_display_metadata(self, metadata: dict) -> dict:
        """Filtra y formatea metadata para lectura segura en UI/API."""
        pass

    def get_sensitive_metadata_keys(self) -> list[str]:
        """Claves que nunca deben exponerse accidentalmente."""
        pass
        
    # TODO: Implementar en base.py el método import_inventory para V1
```

### Contrato Reservado para V2
Los siguientes métodos se postergan a V2 para mantener V1 sin acoplar dependencias de red o infraestructura activa prematuramente:
- `synchronize()`
- `discover_structures()` / `discover_fields()`
- `healthcheck()`
- `validate_location()`
- `get_required_location_roles()`

## 4. Registry y Fallback
Un registro singleton estático (`registry.py`) cargado al inicio (ej. en `apps.py` de `core`).
- **Fail-safe**: Si un `DataSourceType` no tiene un handler registrado explícitamente, el registry **siempre** debe retornar un `GenericDataSourceHandler`. Este handler genérico permite un esquema de metadata vacío o básico, evitando que el sistema colapse por falta de implementación técnica.

## 5. Reglas de Metadata y Versionado
- **Cero flexibilidad no estructurada**: El JSON Schema definido por `get_metadata_schema()` **debe** prohibir atributos no declarados (`"additionalProperties": false`). `metadata` no es un cajón de sastre.
- **Evolución**: Se debe usar un campo explícito `"metadata_version": 1` en lugar de `"$schema_version"`, ya que este último es una palabra reservada en la especificación de JSON Schema y genera confusión.
- **Compatibilidad**: El método `normalize_metadata()` se encargará de migrar estructuras de versiones anteriores a la versión actual de manera transparente.

## 6. Ejecución de Validaciones
**Punto Único de Verdad**: La validación de metadata ocurre exclusivamente a nivel del modelo (DataSource.clean() como punto único de verdad. API/forms deben invocar la validación del modelo. No validar directamente en save() salvo decisión explícita.).
- No se valida en Formularios de Panel ni en Serializers de API.
- Esto garantiza que, independientemente de cómo se cree o actualice un `DataSource` (Shell, API, Portal), las reglas del dominio sean inviolables y no exista duplicación de lógica.

## 7. Relación con DataSourceType
Se utilizará `DataSourceType.code` (ej. `postgres`, `rest_api`) para resolver el handler.
- **Ventajas**: No requiere modificar el modelo `DataSourceType` agregando campos técnicos (`handler_key`). Mantiene la base de datos agnóstica a la arquitectura interna de código.
- **Desventajas**: Requiere disciplina para que los `code` en producción coincidan con los registrados en código.
- **Decisión**: Es el enfoque más limpio y menos intrusivo.

## 8. Relación con TechnicalAsset y Ubicación
El handler es **dominio lógico**. No debe almacenar detalles de infraestructura en `metadata`.
- Host, puerto, IP, URL, servidor y storage **pertenecen exclusivamente** a `TechnicalAsset` y `DataSourceLocation`.
- El handler conoce las reglas del tipo de DataSource, pero no dónde vive físicamente.

## 9. Responsabilidades del Handler

### Responsabilidades Permitidas
- Validar, normalizar e interpretar `metadata`.
- Definir esquemas (JSON Schema) estables.
- Proveer defaults lógicos.
- Sugerir jerarquías de estructuras de manera declarativa.

### Responsabilidades Prohibidas (Estrictamente)
- Ejecutar conexiones TCP, UDP, etc.
- Realizar consultas SQL.
- Hacer llamadas HTTP.
- Manejar autenticación a sistemas externos.
- Realizar sincronización o monitoreo.
- Ejecutar health checks.
- Realizar descubrimiento automático de metadatos (eso es V2/Plugins).
- Modificar o interactuar directamente con infraestructura.

## 10. Reglas de Seguridad
- **Jamás** almacenar credenciales, passwords, tokens, API Keys, ni connection strings con secretos en `metadata`.
- `get_display_metadata()` debe usarse activamente antes de enviar datos a serializers de lectura o templates, eliminando cualquier clave definida en `get_sensitive_metadata_keys()` para impedir exposición accidental.

## 11. Handlers V1 Implementados (Sin Infraestructura)

En la V1, los handlers solo declaran la estructura JSON Schema pasiva. NINGUNO de los siguientes campos de conexión debe agregarse a `DataSource.metadata`: `host`, `port`, `ip`, `url`, `sid`, `service_name`, `connection_string`. Esos datos van en `TechnicalAsset`.

- **Generic (`generic`)**: 
  - Handler fallback si no hay uno específico.
  - `metadata` permitida: Solo `{"metadata_version": 1}`. No permite propiedades adicionales.
- **PostgreSQL (`postgresql`)**: 
  - `metadata` obligatoria: `{"metadata_version": 1, "database_name": "hr_db", "schema_default": "public"}`.
  - *Nota*: `database_name` actúa como un identificador lógico del contenedor (el activo catalogado), no es un connection string ni una prueba de conexión.
- **Oracle (`oracle`)**: 
  - `metadata` obligatoria: `{"metadata_version": 1, "database_name": "ORCL", "schema_default": "HR"}`.
  - *Nota*: En Oracle, la conexión real suele usar SID o Service Name, los cuales van en `TechnicalAsset`. En la metadata, `database_name` o el esquema principal identifican el catálogo lógico.
- **Servicio REST Externa (`rest_service`, `rest_api`, `api_rest`)**: 
  - `metadata` obligatoria: `{"metadata_version": 1, "auth_strategy": "OAuth2", "openapi_spec_version": "3.0"}`.
  - *Nota*: `base_path` o `url` no se incluyen aquí, ya que el endpoint base vive en `TechnicalAsset`.

## 12. Backlog de Handlers / Roadmap Técnico

La siguiente lista contiene los tipos de handlers previstos para futuras iteraciones. Actualmente **NO ESTÁN IMPLEMENTADOS**. Cuando se implementen, deberán seguir estrictamente el contrato V1 (solo metadata lógica en `DataSource.metadata`, sin parámetros de infraestructura ni ejecución activa de conexiones):

- `mysql`
- `mssql`
- `bigquery`
- `snowflake`
- `redshift`
- `databricks`
- `synapse`
- `athena`
- `glue`
- `datalake`
- `druid`
- `salesforce`
- `saperp`
- `unitycatalog`
- `dashboards`
- ~~pipelines~~ *(Incorrecto: un pipeline mueve datos, por ende debe modelarse como `Artifact`)*
- `customdatabase`

## 13. Decisiones Abiertas y Clasificación

| Decisión | Estado | Contexto |
|----------|--------|----------|
| Contrato V1 (`validate_metadata`, etc.) | **Aprobada** | Base obligatoria y declarativa. |
| Patrón Strategy/Registry Singleton | **Aprobada** | Estático, cargado en `core/apps.py`. |
| Resolución por `DataSourceType.code` | **Aprobada** | Evita modificar BD. Requiere convención. |
| GenericDataSourceHandler como fallback | **Aprobada** | Protege contra fallos si no hay handler. |
| Validación exclusiva en Modelo | **Aprobada** | Evita duplicar lógica en forms/serializers. |
| Prohibir `additionalProperties` en schema | **Aprobada** | Evita ensuciar `metadata`. |
| Descubrimiento Automático / Red | **V2** | Posponer. Requiere plugins de conectores. |
| Validaciones de `DataSourceLocation` | **V2** | Posponer hasta estabilizar ubicaciones. |

## 13. Arquitectura de Puertos y Ubicación (TechnicalAsset)

El diseño impone una estricta separación entre el activo lógico (`DataSource`) y su infraestructura subyacente. **El puerto no pertenece a `DataSource.metadata`.**

### 13.1 Puertos del Recurso Técnico
Los puertos abiertos o expuestos de un servidor, contenedor o recurso tecnológico pertenecen al dominio de `TechnicalAsset`. En el futuro, un modelo como `TechnicalAssetPort` representará esta superficie (ej. `22/tcp SSH`, `5432/tcp PostgreSQL`).

### 13.2 Puerto usado por un DataSource
Cuando un `DataSource` usa un puerto específico para vivir o exponerse, esa información pertenece al vínculo `DataSourceLocation`.

**Ejemplo - Caso Dockerizado:**
```text
Servidor Linux (TechnicalAsset)
  - 22/tcp SSH
  - 80/tcp HTTP

Docker Host
  - Contenedor PostgreSQL (TechnicalAsset)
      - 5432/tcp interno
      - 15432/tcp publicado
```
El `DataSource` "Base de datos RL Catalog" se vincula mediante un `DataSourceLocation` que define su rol (ej. `HOSTS`) y los puertos internos/publicados utilizados.

### 13.3 Regla estricta para metadata
Se refuerza que `DataSource.metadata` **NUNCA** debe almacenar:
- host
- IP
- puerto
- URL base
- connection string
- ruta física de despliegue
- credenciales

En la V1, esta decisión queda únicamente registrada a nivel documental. La implementación concreta de `TechnicalAssetPort` o la FK de puertos en `DataSourceLocation` se pospone a futuras iteraciones del dominio.
