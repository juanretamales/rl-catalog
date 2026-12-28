window.RL_CONNECTORS = [
  // =========================================================================
  // BASES DE DATOS SQL (RELACIONALES)
  // =========================================================================
  {
    id: "postgresql",
    name: "PostgreSQL",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "postgresql",
    keywords: "postgresql postgres pg sql pgvector relacional rdbms",
    summary: "Introspección completa de esquemas, tablas, vistas, PK/FK, comentarios DDL, pgvector y estadísticas nativas desde pg_catalog.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "pgvector", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario PostgreSQL de solo lectura (ej. rl_probe_ro) con USAGE en esquemas y lectura en pg_catalog / information_schema.",
      "Conectividad únicamente desde rl-probe hacia el puerto 5432."
    ],
    probeConfig: `targets:\n  - id: pg-produccion\n    connector: postgresql\n    host: 10.0.1.25\n    port: 5432\n    database: core_db\n    user: rl_probe_ro\n    password_env: PG_PASSWORD`,
    platformSteps: [
      "Registra o vincula tu nodo rl-probe en Panel → Probe Nodes.",
      "Explora el target pg-produccion e importa DataSources, Structures y Fields.",
      "Asigna Data Owners, visibilidad (IOR/RSI/RES) y glosario."
    ],
    securityNotes: "Las credenciales viven exclusivamente en el host de rl-probe; Django nunca almacena contraseñas de base de datos."
  },
  {
    id: "mysql",
    name: "MySQL / MariaDB",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "mysql",
    keywords: "mysql mariadb sql relacional rdbms",
    summary: "Extracción de metadatos desde information_schema, relaciones referenciales, índices y estimación de filas sin consultas pesadas.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario MySQL/MariaDB con privilegio mínimo SELECT sobre information_schema y bases objetivo.",
      "Acceso interno desde rl-probe al puerto 3306."
    ],
    probeConfig: `targets:\n  - id: mysql-erp\n    connector: mysql\n    host: 10.0.2.15\n    port: 3306\n    database: erp_db\n    user: rl_probe_ro\n    password_env: MYSQL_PASSWORD`,
    platformSteps: [
      "Incluye mysql-erp en allowed_sources del Probe.",
      "Importa tablas y vistas desde Panel → Probe Nodes → Explore."
    ],
    securityNotes: "Obtiene table_rows y data_length desde information_schema.tables sin bloquear tablas transaccionales."
  },
  {
    id: "oracle",
    name: "Oracle Database",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/oracle.svg",
    keywords: "oracle plsql xe relacional rdbms",
    summary: "Driver nativo en Go (sin InstantClient pesado) para extraer esquemas, tablas, vistas, restricciones y usuarios autorizados.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Sin InstantClient", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Cuenta Oracle con CREATE SESSION y SELECT sobre ALL_TABLES, ALL_TAB_COLUMNS, ALL_CONSTRAINTS y ALL_VIEWS."
    ],
    probeConfig: `targets:\n  - id: oracle-finanzas\n    connector: oracle\n    host: 10.0.3.10\n    port: 1521\n    database: ORCLPDB1\n    user: rl_probe_ro\n    password_env: ORA_PASSWORD`,
    platformSteps: [
      "Verifica conectividad desde Panel → Probe Nodes → Explore.",
      "Importa esquemas autorizados con reconciliación SemVer."
    ],
    securityNotes: "Respeta effectiveScope local para excluir esquemas internos del sistema (SYS, SYSTEM)."
  },
  {
    id: "sqlserver",
    name: "SQL Server",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/devicon/microsoftsqlserver.svg",
    keywords: "sql server mssql tsql microsoft relacional",
    summary: "Catálogo de tablas, vistas, múltiples esquemas, tipos de datos y relaciones referenciales desde vistas del sistema sys.*.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría Nativa", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Login con VIEW DEFINITION y lectura sobre sys.tables, sys.columns y sys.foreign_keys."
    ],
    probeConfig: `targets:\n  - id: mssql-dw\n    connector: sqlserver\n    host: 10.0.4.20\n    port: 1433\n    database: AdventureWorksDW\n    user: rl_probe_ro\n    password_env: MSSQL_PASSWORD`,
    platformSteps: [
      "Habilita mssql-dw en el Probe e importa estructuras y llaves foráneas."
    ],
    securityNotes: "Lee particiones y estadísticas de sys.dm_db_partition_stats sin bloquear filas."
  },
  {
    id: "sqlite",
    name: "SQLite",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "sqlite",
    keywords: "sqlite embebido archivo sql local",
    summary: "Introspección en modo solo lectura de archivos SQLite locales mediante sqlite_master y PRAGMA table_info/foreign_key_list.",
    features: [
      { label: "Tablas y Vistas", supported: true },
      { label: "PK / FK", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso de lectura al archivo .sqlite / .db desde el host de rl-probe."
    ],
    probeConfig: `targets:\n  - id: sqlite-local\n    connector: sqlite\n    database: /data/analytics.db`,
    platformSteps: [
      "Registra el target en config.yaml y sincroniza desde Panel → Probe Nodes."
    ],
    securityNotes: "Abre el archivo en modo ?mode=ro impidiendo cualquier escritura."
  },
  {
    id: "duckdb",
    name: "DuckDB",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "duckdb",
    keywords: "duckdb analitico olap parquet sql",
    summary: "Descubrimiento de esquemas, tablas y vistas analíticas en archivos DuckDB locales en modo solo lectura.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "Analítico OLAP", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso de lectura al archivo DuckDB desde rl-probe."
    ],
    probeConfig: `targets:\n  - id: duckdb-olap\n    connector: duckdb\n    database: /data/warehouse.duckdb`,
    platformSteps: [
      "Sincroniza desde Panel → Probe Nodes → Explore."
    ],
    securityNotes: "Ejecución estricta en modo solo lectura sin alterar archivos."
  },
  {
    id: "clickhouse",
    name: "ClickHouse",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "clickhouse",
    keywords: "clickhouse olap columnar analitico sql",
    summary: "Extracción de bases, tablas, motores, columnas y métricas de almacenamiento desde system.tables y system.columns.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "Volumetría Nativa", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario ClickHouse con permiso SELECT sobre system.tables y system.columns."
    ],
    probeConfig: `targets:\n  - id: ch-eventos\n    connector: clickhouse\n    host: 10.0.5.10\n    port: 8123\n    database: analytics\n    user: rl_probe_ro\n    password_env: CH_PASSWORD`,
    platformSteps: [
      "Importa las tablas columnares y documenta particiones y retención."
    ],
    securityNotes: "Consulta únicamente tablas del sistema sin escanear datos de eventos."
  },
  {
    id: "trino",
    name: "Trino",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "trino",
    keywords: "trino presto sql federado lakehouse",
    summary: "Introspección federada de catálogos, esquemas, tablas y columnas expuestos en clústeres Trino.",
    features: [
      { label: "Catálogos Federados", supported: true },
      { label: "Esquemas y Tablas", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso HTTP/HTTPS al coordinador Trino y permisos de lectura en information_schema."
    ],
    probeConfig: `targets:\n  - id: trino-lake\n    connector: trino\n    host: 10.0.5.30\n    port: 8088\n    database: tpch\n    user: rl_probe`,
    platformSteps: [
      "Importa las vistas y tablas federadas hacia RL Catalog."
    ],
    securityNotes: "Solo consulta metadatos de information_schema."
  },

  // =========================================================================
  // WAREHOUSES & LAKEHOUSE
  // =========================================================================
  {
    id: "iceberg",
    name: "Apache Iceberg",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSlug: "apache",
    keywords: "iceberg iceberg_rest lakehouse parquet tablas",
    summary: "Conector para Iceberg REST Catalog que descubre namespaces, tablas, esquemas de columnas y snapshots activos.",
    features: [
      { label: "Namespaces y Tablas", supported: true },
      { label: "Esquemas Iceberg", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Endpoint del catálogo REST de Apache Iceberg accesible desde rl-probe."
    ],
    probeConfig: `targets:\n  - id: iceberg-lake\n    connector: iceberg_rest\n    host: 10.0.6.10\n    port: 8181\n    database: iceberg_local`,
    platformSteps: [
      "Importa los namespaces y tablas Iceberg en RL Catalog."
    ],
    securityNotes: "Solo lee metadatos del REST Catalog sin descargar archivos Parquet."
  },
  {
    id: "snowflake",
    name: "Snowflake",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "BETA",
    iconSlug: "snowflake",
    keywords: "snowflake cloud warehouse sql",
    summary: "Conector Beta para descubrir bases de datos, esquemas, tablas y vistas en Snowflake mediante INFORMATION_SCHEMA.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "Volumetría Nativa", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Rol Snowflake con privilegios USAGE y REFERENCES/SELECT en metadatos.",
      "Conector en estado Beta: requiere validación contra cuenta Snowflake real."
    ],
    probeConfig: `targets:\n  - id: snowflake-dwh\n    connector: snowflake\n    host: account.snowflakecomputing.com\n    database: ANALYTICS_DB\n    user: rl_probe_ro\n    password_env: SF_PASSWORD`,
    platformSteps: [
      "Registra el target en config.yaml y valida la conexión en Panel → Explore."
    ],
    securityNotes: "No levanta warehouses pesados para conteos; usa metadatos de catálogo."
  },
  {
    id: "bigquery",
    name: "Google BigQuery",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSlug: "googlebigquery",
    keywords: "bigquery gcp google cloud warehouse",
    summary: "Conector Beta para catalogar proyectos, datasets, tablas y columnas de BigQuery vía API de metadatos.",
    features: [
      { label: "Datasets y Tablas", supported: true },
      { label: "Esquemas Anidados", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Service Account con rol BigQuery Metadata Viewer (roles/bigquery.metadataViewer).",
      "Validado con emulador local; pendiente prueba en proyecto GCP productivo."
    ],
    probeConfig: `targets:\n  - id: bq-analytics\n    connector: bigquery\n    database: mi-proyecto-gcp`,
    platformSteps: [
      "Configura credenciales de Service Account en el host de rl-probe y sincroniza desde Panel."
    ],
    securityNotes: "Usa exclusivamente la API de metadatos sin lanzar jobs de consulta SQL."
  },
  {
    id: "databricks",
    name: "Databricks",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSlug: "databricks",
    keywords: "databricks unity catalog spark delta lake",
    summary: "Conector Beta para listar catálogos, esquemas, tablas y volúmenes registrados en Databricks Unity Catalog.",
    features: [
      { label: "Unity Catalog", supported: true },
      { label: "Tablas y Volúmenes", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Workspace URL y Personal Access Token con permisos de lectura en Unity Catalog.",
      "Conector en estado Beta: pendiente validación en workspace Databricks real."
    ],
    probeConfig: `targets:\n  - id: dbx-unity\n    connector: databricks\n    spec_url: "https://adb-xxxx.azuredatabricks.net"\n    password_env: DBX_TOKEN`,
    platformSteps: [
      "Registra el workspace en config.yaml y sincroniza desde Panel → Probe Nodes."
    ],
    securityNotes: "Token almacenado únicamente en el host de rl-probe."
  },
  {
    id: "ducklake",
    name: "DuckLake",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "BETA",
    iconSlug: "duckdb",
    keywords: "ducklake lakehouse duckdb snapshots",
    summary: "Conector Beta para inspeccionar catálogos DuckLake, tablas versionadas y metadatos de almacenamiento.",
    features: [
      { label: "Tablas y Snapshots", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso de lectura al catálogo DuckLake desde rl-probe."
    ],
    probeConfig: `targets:\n  - id: ducklake-main\n    connector: ducklake\n    database: /data/ducklake.db`,
    platformSteps: [
      "Sincroniza desde Panel → Probe Nodes."
    ],
    securityNotes: "Inspección de metadatos en modo solo lectura."
  },

  // =========================================================================
  // NOSQL, VECTOR & CACHE
  // =========================================================================
  {
    id: "mongodb",
    name: "MongoDB",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "mongodb",
    keywords: "mongodb mongo nosql json bson colecciones documentos",
    summary: "Inferencia de esquema sobre colecciones JSON/BSON mediante muestreo acotado y seguro de solo lectura.",
    features: [
      { label: "Colecciones y Campos", supported: true },
      { label: "Muestreo Acotado", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario MongoDB con rol read únicamente sobre la base objetivo."
    ],
    probeConfig: `targets:\n  - id: mongo-eventos\n    connector: mongodb\n    host: 10.0.5.12\n    port: 27017\n    database: eventos\n    user: rl_probe_ro\n    password_env: MONGO_PASSWORD`,
    platformSteps: [
      "Sincroniza el target y documenta los campos inferidos en la ficha del DataSource."
    ],
    securityNotes: "Solo infiere nombres y tipos de campo sin persistir documentos de negocio."
  },
  {
    id: "redis",
    name: "Redis",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "redis",
    keywords: "redis cache key-value nosql memoria",
    summary: "Inspección de keyspaces, prefijos de claves y tipos de estructura (string, hash, list, set, zset) mediante SCAN acotado.",
    features: [
      { label: "Keyspaces y Prefijos", supported: true },
      { label: "SCAN No Bloqueante", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario Redis ACL con permisos de solo lectura (INFO, DBSIZE, SCAN, TYPE)."
    ],
    probeConfig: `targets:\n  - id: redis-cache\n    connector: redis\n    host: 10.0.5.20\n    port: 6379`,
    platformSteps: [
      "Importa los patrones de claves detectados como estructuras del DataSource."
    ],
    securityNotes: "Nunca usa KEYS * ni lee valores de claves sensibles."
  },
  {
    id: "qdrant",
    name: "Qdrant",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "qdrant",
    keywords: "qdrant vector store embeddings rag ia",
    summary: "Descubrimiento de colecciones vectoriales, dimensiones, métrica de distancia (Cosine/Dot/Euclid) y conteo de puntos.",
    features: [
      { label: "Colecciones Vectoriales", supported: true },
      { label: "Dimensiones y Métrica", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso HTTP a la API de Qdrant (puerto 6333)."
    ],
    probeConfig: `targets:\n  - id: qdrant-rag\n    connector: qdrant\n    host: 10.0.5.40\n    port: 6333`,
    platformSteps: [
      "Importa las colecciones como Vector Store y enlázalas a tus pipelines RAG."
    ],
    securityNotes: "Solo consulta metadatos de colección sin leer payloads ni vectores."
  },
  {
    id: "neo4j",
    name: "Neo4j",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "neo4j",
    keywords: "neo4j grafo graph cypher nosql",
    summary: "Extracción de labels de nodos, tipos de relaciones y propiedades desde el esquema del grafo Neo4j.",
    features: [
      { label: "Labels y Relaciones", supported: true },
      { label: "Propiedades", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario Neo4j con rol reader y acceso HTTP/Bolt."
    ],
    probeConfig: `targets:\n  - id: neo4j-graph\n    connector: neo4j\n    host: 10.0.5.50\n    port: 7474\n    user: neo4j\n    password_env: NEO4J_PASSWORD`,
    platformSteps: [
      "Importa labels y relaciones como estructuras del catálogo."
    ],
    securityNotes: "Ejecuta únicamente consultas de esquema de solo lectura."
  },
  {
    id: "cassandra",
    name: "Apache Cassandra",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "apachecassandra",
    keywords: "cassandra scylla nosql cql keyspaces",
    summary: "Introspección de keyspaces, tablas, partition/clustering keys y columnas desde system_schema.",
    features: [
      { label: "Keyspaces y Tablas", supported: true },
      { label: "Partition Keys", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso CQL (puerto 9042) con permiso SELECT sobre system_schema."
    ],
    probeConfig: `targets:\n  - id: cassandra-logs\n    connector: cassandra\n    host: 10.0.5.60\n    port: 9042`,
    platformSteps: [
      "Sincroniza keyspaces y tablas desde Panel → Probe Nodes."
    ],
    securityNotes: "Lee exclusivamente system_schema sin consultar tablas de datos."
  },
  {
    id: "opensearch",
    name: "OpenSearch",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "opensearch",
    keywords: "opensearch elasticsearch indices busqueda json",
    summary: "Catalogación de índices, mappings de campos, tipos y conteo de documentos vía API _cat/indices y _mapping.",
    features: [
      { label: "Índices y Mappings", supported: true },
      { label: "Volumetría Nativa", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso HTTP/HTTPS de solo lectura a _cat/indices y _mapping."
    ],
    probeConfig: `targets:\n  - id: opensearch-logs\n    connector: opensearch\n    host: 10.0.5.70\n    port: 9200`,
    platformSteps: [
      "Importa índices y campos mapeados hacia RL Catalog."
    ],
    securityNotes: "No ejecuta búsquedas _search sobre documentos indexados."
  },
  {
    id: "dynamodb",
    name: "Amazon DynamoDB",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/aws-dynamodb.svg",
    keywords: "dynamodb aws nosql tablas cloud",
    summary: "Conector Beta para listar tablas DynamoDB, claves primarias, índices secundarios (GSI/LSI) y conteo aproximado.",
    features: [
      { label: "Tablas y Claves", supported: true },
      { label: "Índices GSI / LSI", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Credenciales IAM con permisos dynamodb:ListTables y dynamodb:DescribeTable.",
      "Validado con emulador local; pendiente prueba en AWS productivo."
    ],
    probeConfig: `targets:\n  - id: dynamo-prod\n    connector: dynamodb\n    service_name: us-east-1`,
    platformSteps: [
      "Configura el perfil IAM en el host del Probe y sincroniza desde Panel."
    ],
    securityNotes: "Usa únicamente ListTables y DescribeTable; nunca ejecuta Scan ni Query."
  },

  // =========================================================================
  // STORAGE & OBJECT
  // =========================================================================
  {
    id: "s3",
    name: "Amazon S3 / MinIO",
    category: "storage",
    categoryLabel: "Storage & Object",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/aws-s3.svg",
    keywords: "s3 minio aws buckets object storage parquet csv",
    summary: "Descubrimiento de buckets y prefijos/carpetas en S3 o MinIO compatible mediante ListBuckets y ListObjectsV2.",
    features: [
      { label: "Buckets y Prefijos", supported: true },
      { label: "Compatible MinIO", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Permisos s3:ListAllMyBuckets y s3:ListBucket (sin s3:GetObject ni escritura)."
    ],
    probeConfig: `targets:\n  - id: s3-datalake\n    connector: s3\n    spec_url: "http://10.0.6.20:9000"\n    service_name: us-east-1`,
    platformSteps: [
      "Importa buckets y prefijos como DataSources de almacenamiento."
    ],
    securityNotes: "No descarga objetos ni lee contenido de archivos."
  },
  {
    id: "gcs",
    name: "Google Cloud Storage",
    category: "storage",
    categoryLabel: "Storage & Object",
    status: "VALIDADO",
    iconSlug: "googlecloudstorage",
    keywords: "gcs google cloud storage buckets",
    summary: "Listado de buckets y prefijos de objetos en Google Cloud Storage en modo solo lectura.",
    features: [
      { label: "Buckets y Prefijos", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Rol Storage Object Viewer / Legacy Bucket Reader."
    ],
    probeConfig: `targets:\n  - id: gcs-lake\n    connector: gcs\n    host: 10.0.6.25\n    port: 4443`,
    platformSteps: [
      "Sincroniza buckets desde Panel → Probe Nodes."
    ],
    securityNotes: "Solo lista metadatos de buckets y prefijos."
  },
  {
    id: "azureblob",
    name: "Azure Blob Storage",
    category: "storage",
    categoryLabel: "Storage & Object",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/microsoft-azure.svg",
    keywords: "azure blob adls storage contenedores microsoft",
    summary: "Catalogación de contenedores y prefijos en Azure Blob Storage / Azurite mediante autenticación SharedKey o SAS Read-Only.",
    features: [
      { label: "Contenedores y Prefijos", supported: true },
      { label: "Compatible Azurite", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Cuenta de almacenamiento con permiso de listado de contenedores y blobs."
    ],
    probeConfig: `targets:\n  - id: azure-lake\n    connector: azure_blob\n    spec_url: "https://micuenta.blob.core.windows.net"\n    user: micuenta\n    password_env: AZURE_STORAGE_KEY`,
    platformSteps: [
      "Importa contenedores y prefijos en RL Catalog."
    ],
    securityNotes: "No descarga contenido de blobs."
  },

  // =========================================================================
  // PIPELINES & ELT
  // =========================================================================
  {
    id: "prefect",
    name: "Prefect",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconSlug: "prefect",
    keywords: "prefect flujos orquestacion pipelines etl",
    summary: "Extracción de flows, deployments y estados de ejecución desde la API de Prefect para alimentar el linaje operativo.",
    features: [
      { label: "Flows y Deployments", supported: true },
      { label: "Linaje de Procesos", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso HTTP de lectura a la API de Prefect (puerto 4200)."
    ],
    probeConfig: `targets:\n  - id: prefect-etl\n    connector: prefect\n    host: 10.0.7.10\n    port: 4200`,
    platformSteps: [
      "Importa los flows y vincúlalos como Artifacts en el Mapa Estelar."
    ],
    securityNotes: "Solo lee definiciones de flows; nunca dispara ejecuciones."
  },
  {
    id: "airflow",
    name: "Apache Airflow",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconSlug: "apacheairflow",
    keywords: "airflow dags orquestacion pipelines etl",
    summary: "Conector Beta para descubrir DAGs, tareas y programación desde la API REST de Apache Airflow.",
    features: [
      { label: "DAGs y Tareas", supported: true },
      { label: "Linaje de Procesos", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario Airflow con rol Viewer y acceso a /api/v1/dags.",
      "Conector en estado Beta: pendiente validación contra instancia Airflow real."
    ],
    probeConfig: `targets:\n  - id: airflow-prod\n    connector: airflow\n    host: 10.0.7.15\n    port: 8080\n    user: airflow_ro\n    password_env: AIRFLOW_PASSWORD`,
    platformSteps: [
      "Sincroniza DAGs desde Panel → Probe Nodes."
    ],
    securityNotes: "No dispara ni pausa DAGs."
  },
  {
    id: "dbt",
    name: "dbt (manifest.json)",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "BETA",
    iconUrl: "https://api.iconify.design/logos/dbt-icon.svg",
    keywords: "dbt modelos sql transformacion linaje manifest",
    summary: "Conector Beta que lee artefactos manifest.json de dbt para catalogar modelos, tests y dependencias entre tablas.",
    features: [
      { label: "Modelos y Dependencias", supported: true },
      { label: "Linaje SQL", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso de lectura al archivo manifest.json generado por dbt.",
      "Conector en estado Beta."
    ],
    probeConfig: `targets:\n  - id: dbt-core\n    connector: dbt\n    spec_url: "/opt/dbt/target/manifest.json"`,
    platformSteps: [
      "Importa modelos y dependencias hacia el mapa de linaje."
    ],
    securityNotes: "Lee únicamente el JSON compilado sin ejecutar dbt run."
  },
  {
    id: "celery",
    name: "Celery",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconSlug: "celery",
    keywords: "celery workers colas tareas python",
    summary: "Conector Beta para inventariar workers y tareas registradas vía Flower / inspección de colas.",
    features: [
      { label: "Workers y Tareas", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso de lectura a la API de Flower o endpoint de inspección.",
      "Conector en estado Beta."
    ],
    probeConfig: `targets:\n  - id: celery-workers\n    connector: celery\n    host: 10.0.7.25\n    port: 5555`,
    platformSteps: [
      "Registra el target en config.yaml y sincroniza desde Panel."
    ],
    securityNotes: "Solo lectura de estado de workers sin encolar tareas."
  },

  // =========================================================================
  // BI & OBSERVABILIDAD
  // =========================================================================
  {
    id: "superset",
    name: "Apache Superset",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "apachesuperset",
    keywords: "superset bi dashboards charts datasets",
    summary: "Catalogación de dashboards, charts y datasets publicados en Apache Superset vía su API REST.",
    features: [
      { label: "Dashboards y Charts", supported: true },
      { label: "Datasets Origen", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario Superset con permiso de lectura sobre /api/v1/dashboard/ y /api/v1/dataset/."
    ],
    probeConfig: `targets:\n  - id: superset-bi\n    connector: superset\n    host: 10.0.8.10\n    port: 8087\n    user: rl_viewer\n    password_env: SUPERSET_PASSWORD`,
    platformSteps: [
      "Importa dashboards y enlázalos con las bases de datos que los alimentan."
    ],
    securityNotes: "Solo lee metadatos de dashboards sin ejecutar queries de gráficos."
  },
  {
    id: "grafana",
    name: "Grafana",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "grafana",
    keywords: "grafana dashboards observabilidad metricas",
    summary: "Inventario de dashboards, carpetas y datasources configurados en Grafana.",
    features: [
      { label: "Dashboards y Carpetas", supported: true },
      { label: "DataSources", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "API Token o usuario Viewer de Grafana."
    ],
    probeConfig: `targets:\n  - id: grafana-obs\n    connector: grafana\n    host: 10.0.8.15\n    port: 3000\n    user: admin\n    password_env: GRAFANA_PASSWORD`,
    platformSteps: [
      "Sincroniza dashboards de monitoreo en RL Catalog."
    ],
    securityNotes: "No modifica paneles ni consulta series temporales pesadas."
  },
  {
    id: "prometheus",
    name: "Prometheus",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "prometheus",
    keywords: "prometheus metricas observabilidad series",
    summary: "Descubrimiento de nombres de métricas, metadatos HELP/TYPE y targets activos desde /api/v1/metadata.",
    features: [
      { label: "Métricas y Tipos", supported: true },
      { label: "Targets", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso HTTP de lectura al servidor Prometheus (puerto 9090)."
    ],
    probeConfig: `targets:\n  - id: prom-prod\n    connector: prometheus\n    host: 10.0.8.20\n    port: 9090`,
    platformSteps: [
      "Importa el catálogo de métricas disponibles."
    ],
    securityNotes: "Solo lee metadatos de métricas sin ejecutar PromQL pesados."
  },
  {
    id: "metabase",
    name: "Metabase",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "metabase",
    keywords: "metabase bi dashboards preguntas",
    summary: "Conector Beta para listar colecciones, dashboards y preguntas guardadas desde la API de Metabase.",
    features: [
      { label: "Dashboards y Cards", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Credenciales de solo lectura en Metabase.",
      "Conector en estado Beta: pendiente validación en instancia real."
    ],
    probeConfig: `targets:\n  - id: metabase-bi\n    connector: metabase\n    host: 10.0.8.25\n    port: 3000\n    user: rl_viewer\n    password_env: METABASE_PASSWORD`,
    platformSteps: [
      "Sincroniza desde Panel → Probe Nodes."
    ],
    securityNotes: "Solo consulta metadatos sin ejecutar preguntas."
  },
  {
    id: "powerbi",
    name: "Power BI",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "BETA",
    iconUrl: "https://api.iconify.design/logos/microsoft-power-bi.svg",
    keywords: "powerbi microsoft bi reportes workspaces",
    summary: "Conector Beta para inventariar workspaces, datasets y reportes de Power BI mediante Admin/Scanner APIs.",
    features: [
      { label: "Workspaces y Reportes", supported: true },
      { label: "Datasets", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "App Registration en Entra ID con permisos Power BI Read-Only.",
      "Conector en estado Beta: requiere tenant Microsoft real."
    ],
    probeConfig: `targets:\n  - id: powerbi-corp\n    connector: powerbi\n    password_env: POWERBI_TOKEN`,
    platformSteps: [
      "Configura el Service Principal en el host de rl-probe."
    ],
    securityNotes: "Token OAuth residente únicamente en rl-probe."
  },
  {
    id: "tableau",
    name: "Tableau",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "BETA",
    iconUrl: "https://api.iconify.design/logos/tableau-icon.svg",
    keywords: "tableau bi workbooks dashboards",
    summary: "Conector Beta para catalogar sitios, proyectos, workbooks y datasources desde Tableau REST API.",
    features: [
      { label: "Workbooks y Vistas", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Personal Access Token de lectura en Tableau Server / Cloud.",
      "Conector en estado Beta."
    ],
    probeConfig: `targets:\n  - id: tableau-bi\n    connector: tableau\n    spec_url: "https://tableau.internal"\n    password_env: TABLEAU_PAT`,
    platformSteps: [
      "Sincroniza workbooks desde Panel → Probe Nodes."
    ],
    securityNotes: "Solo lectura de metadatos vía REST API."
  },
  {
    id: "looker",
    name: "Looker",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "BETA",
    iconSlug: "looker",
    keywords: "looker google bi lookml dashboards",
    summary: "Conector Beta para descubrir dashboards, looks y modelos LookML desde la API de Looker.",
    features: [
      { label: "Dashboards y Explores", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "API3 Client ID / Secret de solo lectura en Looker.",
      "Conector en estado Beta."
    ],
    probeConfig: `targets:\n  - id: looker-bi\n    connector: looker\n    spec_url: "https://company.looker.com:19999"\n    password_env: LOOKER_SECRET`,
    platformSteps: [
      "Sincroniza modelos y dashboards desde Panel."
    ],
    securityNotes: "Credenciales API3 aisladas en el host del Probe."
  },

  // =========================================================================
  // MENSAJERÍA & STREAMING
  // =========================================================================
  {
    id: "kafka",
    name: "Apache Kafka",
    category: "messaging",
    categoryLabel: "Mensajería & Streaming",
    status: "VALIDADO",
    iconSlug: "apachekafka",
    keywords: "kafka redpanda streaming topics eventos",
    summary: "Descubrimiento de tópicos, particiones y réplicas en clústeres Kafka o Redpanda compatibles.",
    features: [
      { label: "Tópicos y Particiones", supported: true },
      { label: "Compatible Redpanda", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Conectividad TCP hacia el broker Kafka / Redpanda."
    ],
    probeConfig: `targets:\n  - id: kafka-events\n    connector: kafka\n    host: 10.0.9.10\n    port: 9092`,
    platformSteps: [
      "Importa los tópicos como estructuras y conéctalos con productores/consumidores."
    ],
    securityNotes: "Solo lee metadatos de tópicos; jamás consume mensajes del stream."
  },
  {
    id: "rabbitmq",
    name: "RabbitMQ",
    category: "messaging",
    categoryLabel: "Mensajería & Streaming",
    status: "VALIDADO",
    iconSlug: "rabbitmq",
    keywords: "rabbitmq amqp colas exchanges mensajeria",
    summary: "Inventario de vhosts, colas, exchanges y conteo de mensajes vía RabbitMQ Management API.",
    features: [
      { label: "Colas y Exchanges", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario con tag monitoring en RabbitMQ Management HTTP API (puerto 15672)."
    ],
    probeConfig: `targets:\n  - id: rabbitmq-bus\n    connector: rabbitmq\n    host: 10.0.9.20\n    port: 15672\n    user: rl_monitor\n    password_env: RABBIT_PASSWORD`,
    platformSteps: [
      "Sincroniza colas y exchanges desde Panel → Probe Nodes."
    ],
    securityNotes: "Nunca hace basic.get ni consume mensajes de las colas."
  },
  {
    id: "nats",
    name: "NATS / JetStream",
    category: "messaging",
    categoryLabel: "Mensajería & Streaming",
    status: "VALIDADO",
    iconSlug: "natsdotio",
    keywords: "nats jetstream streams mensajeria eventos",
    summary: "Inspección de streams JetStream, subjects y estadísticas desde el endpoint de monitoreo de NATS.",
    features: [
      { label: "Streams y Subjects", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Acceso HTTP al puerto de monitoreo NATS (ej. 8222)."
    ],
    probeConfig: `targets:\n  - id: nats-stream\n    connector: nats\n    host: 10.0.9.30\n    port: 8222`,
    platformSteps: [
      "Importa streams y subjects en RL Catalog."
    ],
    securityNotes: "Consulta exclusivamente /jsz y /varz de monitoreo."
  },

  // =========================================================================
  // APIS, AGENTES & IA
  // =========================================================================
  {
    id: "openapi",
    name: "OpenAPI / Swagger",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSlug: "openapiinitiative",
    keywords: "openapi swagger rest api endpoints json yaml",
    summary: "Catalogación automática de endpoints REST, métodos HTTP y esquemas JSON desde especificaciones OpenAPI 3.x / Swagger.",
    features: [
      { label: "Endpoints y Métodos", supported: true },
      { label: "Diagrama API Interactivo", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "URL interna o archivo local con el documento openapi.json / swagger.yaml."
    ],
    probeConfig: `targets:\n  - id: api-pagos\n    connector: openapi\n    spec_url: "http://10.0.10.5:8080/api/schema/"`,
    platformSteps: [
      "Sincroniza el contrato y conecta los endpoints con sus bases de datos en el linaje."
    ],
    securityNotes: "Solo lee la especificación; jamás invoca endpoints productivos."
  },
  {
    id: "mcp",
    name: "Servidores MCP",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSlug: "anthropic",
    keywords: "mcp model context protocol agentes tools ia",
    summary: "Descubre servidores Model Context Protocol (MCP) y cataloga sus herramientas invocables vía JSON-RPC tools/list.",
    features: [
      { label: "Catálogo de Tools", supported: true },
      { label: "Linaje Agente → Datos", supported: true },
      { label: "Sin Ejecución de Tools", supported: true }
    ],
    requirements: [
      "Endpoint HTTP/SSE del servidor MCP con soporte de tools/list."
    ],
    probeConfig: `targets:\n  - id: mcp-soporte\n    connector: mcp\n    spec_url: "http://10.0.10.40:9000/mcp"`,
    platformSteps: [
      "Importa el servidor como mcp_server y asigna responsable Human Oversight."
    ],
    securityNotes: "Únicamente invoca tools/list; nunca ejecuta tools/call."
  },
  {
    id: "mlflow",
    name: "MLflow Registry",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSlug: "mlflow",
    keywords: "mlflow modelos ia machine learning registry stages",
    summary: "Sincroniza modelos registrados en MLflow, versiones, stages y metadatos para gobierno y cumplimiento EU AI Act.",
    features: [
      { label: "Modelos y Versiones", supported: true },
      { label: "Model Cards & EU AI Act", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Tracking / Registry URI de MLflow accesible desde rl-probe."
    ],
    probeConfig: `targets:\n  - id: mlflow-corp\n    connector: mlflow\n    spec_url: "http://10.0.10.12:5000"`,
    platformSteps: [
      "Importa modelos, completa la Model Card y vincula datasets de entrenamiento."
    ],
    securityNotes: "Solo lee metadatos del registro sin descargar pesos del modelo."
  },
  {
    id: "ollama",
    name: "Ollama",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSlug: "ollama",
    keywords: "ollama llm local ia inferencia modelos",
    summary: "Inventario de LLMs desplegados en infraestructura local/on-premise con familia, cuantización y parámetros.",
    features: [
      { label: "Modelos Locales", supported: true },
      { label: "Sin Prompts ni Inferencia", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "API HTTP de Ollama accesible desde rl-probe (puerto 11434)."
    ],
    probeConfig: `targets:\n  - id: ollama-gpu-01\n    connector: ollama\n    host: 10.0.11.5\n    port: 11434`,
    platformSteps: [
      "Sincroniza el nodo Ollama y clasifícalo como LOCAL_ON_PREM."
    ],
    securityNotes: "Solo consulta /api/tags y /api/show; nunca ejecuta /api/generate."
  },
  // =========================================================================
  // CONECTORES ADICIONALES EN RL-PROBE (VALIDADOS & BETA)
  // =========================================================================
  {
    id: "questdb",
    name: "QuestDB",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="11.5" cy="11.5" r="7.5" stroke="#D14671" stroke-width="2.5"/><path d="M14.5 14.5L20 20" stroke="#D14671" stroke-width="2.5" stroke-linecap="round"/><circle cx="11.5" cy="11.5" r="2.5" fill="#D14671"/></svg>`,
    keywords: "questdb timeseries tsdb sql pgwire",
    summary: "Introspección de tablas de series temporales, columnas y particiones vía API SQL/PGWire de QuestDB.",
    features: [
      { label: "Tablas Time-Series", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP/PGWire de solo lectura a QuestDB (puerto 9000 / 8812)."],
    probeConfig: `targets:\n  - id: questdb-ts\n    connector: questdb\n    host: 10.0.12.10\n    port: 9000`,
    platformSteps: ["Importa tablas y esquemas desde Panel → Probe Nodes."],
    securityNotes: "Solo consulta metadatos de tables() y table_columns()."
  },
  {
    id: "influxdb",
    name: "InfluxDB",
    category: "db",
    categoryLabel: "Bases de Datos SQL",
    status: "VALIDADO",
    iconSlug: "influxdb",
    keywords: "influxdb timeseries buckets measurements tsdb",
    summary: "Descubrimiento de buckets, measurements, tag keys y field keys en InfluxDB.",
    features: [
      { label: "Buckets y Measurements", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Token de lectura InfluxDB o acceso HTTP a /api/v2/buckets."],
    probeConfig: `targets:\n  - id: influx-metrics\n    connector: influxdb\n    host: 10.0.12.15\n    port: 8086`,
    platformSteps: ["Sincroniza buckets y measurements hacia RL Catalog."],
    securityNotes: "No ejecuta consultas de series temporales pesadas."
  },
  {
    id: "databend",
    name: "Databend",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 13c0-4.4 3.6-8 8-8 3.6 0 6.7 2.4 7.7 5.7.3 1-.5 2.3-1.6 2.3H6.5c-1.4 0-2.5 1.1-2.5 2.5S5.1 18 6.5 18H18" stroke="#2563EB" stroke-width="2.2" stroke-linecap="round"/></svg>`,
    keywords: "databend cloud warehouse sql olap",
    summary: "Conector Beta para catalogar bases de datos, tablas y columnas en Databend vía HTTP/SQL.",
    features: [
      { label: "Bases y Tablas", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Usuario Databend con SELECT en system.tables / information_schema.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: databend-wh\n    connector: databend\n    host: 10.0.12.20\n    port: 8000`,
    platformSteps: ["Sincroniza desde Panel → Probe Nodes."],
    securityNotes: "Solo lectura de metadatos."
  },
  {
    id: "dremio",
    name: "Dremio",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M4 15c2-4.5 6-7 11-7l5-3-2.5 4.5C19.5 11.5 20 14 19 16.5c-1 2.2-3.5 3.5-6.5 3.5C8 20 5 18 4 15z" fill="#43B7C2"/><circle cx="14.5" cy="12" r="1.3" fill="#FFFFFF"/></svg>`,
    keywords: "dremio lakehouse sql spaces sources",
    summary: "Conector Beta para explorar espacios, fuentes y datasets virtuales en Dremio REST API.",
    features: [
      { label: "Spaces y Datasets", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Token PAT de solo lectura en Dremio.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: dremio-lake\n    connector: dremio\n    host: 10.0.12.25\n    port: 9047`,
    platformSteps: ["Importa datasets virtuales y fuentes desde Panel."],
    securityNotes: "Solo lee el catálogo REST de Dremio."
  },
  {
    id: "druid",
    name: "Apache Druid",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSlug: "apachedruid",
    keywords: "druid olap real-time analytics sql",
    summary: "Conector Beta para listar datasources, segmentos y esquemas de columnas en Apache Druid.",
    features: [
      { label: "DataSources y Segmentos", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP al Router/Coordinator de Apache Druid.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: druid-olap\n    connector: druid\n    host: 10.0.12.30\n    port: 8888`,
    platformSteps: ["Sincroniza datasources OLAP desde Panel."],
    securityNotes: "Consulta exclusivamente INFORMATION_SCHEMA / coordinator metadata."
  },
  {
    id: "pinot",
    name: "Apache Pinot",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M6 3h12l-1.2 6.5A5 5 0 0 1 12 13.5a5 5 0 0 1-4.8-4L6 3z" fill="#147EC2"/><path d="M12 13.5V20M8.5 20h7" stroke="#147EC2" stroke-width="2.2" stroke-linecap="round"/><path d="M7.6 7.5h8.8" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/></svg>`,
    keywords: "pinot olap real-time analytics",
    summary: "Conector Beta para inspeccionar tablas, esquemas y dimensiones/métricas en Apache Pinot.",
    features: [
      { label: "Tablas y Esquemas", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP al Controller de Apache Pinot (puerto 9000).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: pinot-rt\n    connector: pinot\n    host: 10.0.12.35\n    port: 9000`,
    platformSteps: ["Sincroniza tablas Pinot desde Panel."],
    securityNotes: "Solo lee /tables y /schemas del Controller."
  },
  {
    id: "couchbase",
    name: "Couchbase",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "couchbase",
    keywords: "couchbase nosql buckets scopes collections json",
    summary: "Conector Beta para descubrir buckets, scopes y colecciones en clústeres Couchbase.",
    features: [
      { label: "Buckets, Scopes y Colecciones", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Usuario Couchbase con rol Read-Only Admin.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: couchbase-app\n    connector: couchbase\n    host: 10.0.12.40\n    port: 8091`,
    platformSteps: ["Importa buckets y colecciones desde Panel."],
    securityNotes: "Solo lee metadatos del Cluster Manager REST API."
  },
  {
    id: "solr",
    name: "Apache Solr",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconSlug: "apachesolr",
    keywords: "solr search colecciones schema campos",
    summary: "Extracción de colecciones/cores y campos del Schema API de Apache Solr.",
    features: [
      { label: "Colecciones y Campos", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP al Schema API de Apache Solr (puerto 8983)."],
    probeConfig: `targets:\n  - id: solr-search\n    connector: solr\n    host: 10.0.12.45\n    port: 8983`,
    platformSteps: ["Importa colecciones y campos indexados en RL Catalog."],
    securityNotes: "Nunca ejecuta consultas /select sobre documentos."
  },
  {
    id: "dagster",
    name: "Dagster",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/thesvg-color/dagster.svg",
    keywords: "dagster assets jobs orquestacion pipelines",
    summary: "Conector Beta para descubrir Software-Defined Assets, jobs y repositorios vía GraphQL de Dagster.",
    features: [
      { label: "Assets y Jobs", supported: true },
      { label: "Linaje", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP al endpoint GraphQL de Dagster (puerto 3000).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: dagster-etl\n    connector: dagster\n    host: 10.0.13.10\n    port: 3000`,
    platformSteps: ["Sincroniza assets y jobs hacia el mapa de linaje."],
    securityNotes: "Solo ejecuta queries GraphQL de lectura."
  },
  {
    id: "flink",
    name: "Apache Flink",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconSlug: "apacheflink",
    keywords: "flink streaming jobs pipelines",
    summary: "Inventario de jobs en ejecución, vértices y estado desde la REST API del JobManager de Flink.",
    features: [
      { label: "Jobs y Topologías", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP al JobManager de Apache Flink (puerto 8081)."],
    probeConfig: `targets:\n  - id: flink-stream\n    connector: flink\n    host: 10.0.13.15\n    port: 8081`,
    platformSteps: ["Importa jobs de streaming como Artifacts en RL Catalog."],
    securityNotes: "Solo lectura de /jobs/overview sin cancelar ni enviar JARs."
  },
  {
    id: "openlineage",
    name: "OpenLineage",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="6" cy="6" r="3" fill="#F26522"/><circle cx="6" cy="18" r="3" fill="#F26522"/><circle cx="18" cy="12" r="3.5" fill="#F26522"/><path d="M8.7 7.3L14.8 10.6M8.7 16.7L14.8 13.4" stroke="#F26522" stroke-width="2" stroke-linecap="round"/></svg>`,
    keywords: "openlineage marquez linaje eventos metadata",
    summary: "Conector Beta para ingerir namespaces, datasets y jobs desde endpoints compatibles con OpenLineage / Marquez.",
    features: [
      { label: "Datasets y Jobs", supported: true },
      { label: "Linaje Estándar", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a la API de Marquez / OpenLineage.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: marquez-lineage\n    connector: openlineage\n    host: 10.0.13.20\n    port: 5000`,
    platformSteps: ["Sincroniza datasets y jobs hacia el Mapa Estelar."],
    securityNotes: "Solo lee metadatos de linaje."
  },
  {
    id: "loki",
    name: "Grafana Loki",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "grafana",
    keywords: "loki logs labels observabilidad grafana",
    summary: "Descubrimiento de labels y streams de logs indexados desde /loki/api/v1/labels.",
    features: [
      { label: "Labels de Logs", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP de lectura a la API de Grafana Loki (puerto 3100)."],
    probeConfig: `targets:\n  - id: loki-logs\n    connector: loki\n    host: 10.0.14.10\n    port: 3100`,
    platformSteps: ["Importa los streams de logs disponibles."],
    securityNotes: "Solo lista labels; nunca consulta líneas de logs."
  },
  {
    id: "jaeger",
    name: "Jaeger Tracing",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "jaeger",
    keywords: "jaeger tracing opentelemetry servicios spans",
    summary: "Inventario de servicios y operaciones instrumentadas desde la API de Jaeger Query.",
    features: [
      { label: "Servicios y Operaciones", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a Jaeger Query API (puerto 16686)."],
    probeConfig: `targets:\n  - id: jaeger-apm\n    connector: jaeger\n    host: 10.0.14.15\n    port: 16686`,
    platformSteps: ["Sincroniza servicios y operaciones en RL Catalog."],
    securityNotes: "Solo lee /api/services y operaciones sin extraer trazas con payloads."
  },
  {
    id: "alertmanager",
    name: "Alertmanager",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "prometheus",
    keywords: "alertmanager prometheus alertas observabilidad",
    summary: "Listado de alertas activas, receptores y grupos desde /api/v2/alerts.",
    features: [
      { label: "Alertas y Receptores", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a Prometheus Alertmanager (puerto 9093)."],
    probeConfig: `targets:\n  - id: alertmanager-ops\n    connector: alertmanager\n    host: 10.0.14.20\n    port: 9093`,
    platformSteps: ["Sincroniza alertas operativas en RL Catalog."],
    securityNotes: "Solo lectura; nunca crea silences ni modifica reglas."
  },
  {
    id: "lightdash",
    name: "Lightdash",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="2" y="2" width="20" height="20" rx="5" fill="#7158E2"/><path d="M13 6L7.5 13H12L11 18L16.5 11H12L13 6Z" fill="#FFFFFF"/></svg>`,
    keywords: "lightdash bi dashboards dbt",
    summary: "Conector Beta para catalogar proyectos, espacios y dashboards de Lightdash.",
    features: [
      { label: "Proyectos y Dashboards", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Token PAT de Lightdash.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: lightdash-bi\n    connector: lightdash\n    host: 10.0.14.25\n    port: 8080`,
    platformSteps: ["Sincroniza dashboards desde Panel."],
    securityNotes: "Solo lectura de metadatos."
  },
  {
    id: "redash",
    name: "Redash",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "redash",
    keywords: "redash bi dashboards queries",
    summary: "Conector Beta para listar dashboards, queries guardadas y datasources en Redash.",
    features: [
      { label: "Dashboards y Queries", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["API Key de usuario de solo lectura en Redash.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: redash-bi\n    connector: redash\n    host: 10.0.14.30\n    port: 5000`,
    platformSteps: ["Importa dashboards y queries desde Panel."],
    securityNotes: "No ejecuta queries contra bases origen."
  },
  {
    id: "graphite",
    name: "Graphite",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "graphite",
    keywords: "graphite metricas series observabilidad",
    summary: "Conector Beta para descubrir árboles de métricas en Graphite Web API (/metrics/find).",
    features: [
      { label: "Árbol de Métricas", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a Graphite Web (puerto 80).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: graphite-ts\n    connector: graphite\n    host: 10.0.14.35\n    port: 80`,
    platformSteps: ["Importa métricas desde Panel."],
    securityNotes: "Solo consulta /metrics/find."
  },
  {
    id: "mimir",
    name: "Grafana Mimir",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "grafana",
    keywords: "mimir prometheus metricas grafana",
    summary: "Conector Beta para listar métricas y etiquetas en clústeres Grafana Mimir.",
    features: [
      { label: "Métricas y Labels", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP al endpoint Prometheus-compatible de Mimir.", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: mimir-ts\n    connector: mimir\n    host: 10.0.14.40\n    port: 8080`,
    platformSteps: ["Sincroniza métricas desde Panel."],
    securityNotes: "Solo lee metadatos de métricas."
  },
  {
    id: "pyroscope",
    name: "Grafana Pyroscope",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "grafana",
    keywords: "pyroscope profiling observabilidad",
    summary: "Conector Beta para inventariar aplicaciones y perfiles continuos en Pyroscope.",
    features: [
      { label: "Aplicaciones y Perfiles", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a Pyroscope (puerto 4040).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: pyroscope-prof\n    connector: pyroscope\n    host: 10.0.14.45\n    port: 4040`,
    platformSteps: ["Sincroniza aplicaciones perfiladas en RL Catalog."],
    securityNotes: "Solo lectura de metadatos."
  },
  {
    id: "tempo",
    name: "Grafana Tempo",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSlug: "grafana",
    keywords: "tempo tracing opentelemetry grafana",
    summary: "Conector Beta para descubrir servicios y etiquetas de trazas en Grafana Tempo.",
    features: [
      { label: "Servicios y Tags", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a Tempo Query API (puerto 3200).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: tempo-trace\n    connector: tempo\n    host: 10.0.14.50\n    port: 3200`,
    platformSteps: ["Importa servicios trazados en RL Catalog."],
    securityNotes: "Solo lectura de tags sin descargar spans."
  },
  {
    id: "kafkaconnect",
    name: "Kafka Connect",
    category: "messaging",
    categoryLabel: "Mensajería & Streaming",
    status: "VALIDADO",
    iconSlug: "apachekafka",
    keywords: "kafka connect cdc debezium conectores streaming",
    summary: "Conector Beta para inventariar conectores Source/Sink, tareas y tópicos en Kafka Connect.",
    features: [
      { label: "Conectores Source/Sink", supported: true },
      { label: "Linaje CDC", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Acceso HTTP a Kafka Connect REST API (puerto 8083).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: kconnect-cdc\n    connector: kafkaconnect\n    host: 10.0.15.10\n    port: 8083`,
    platformSteps: ["Importa conectores CDC como Artifacts en RL Catalog."],
    securityNotes: "Solo lectura; nunca pausa ni reconfigura conectores."
  },
  {
    id: "salesforce",
    name: "Salesforce",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "BETA",
    iconUrl: "https://api.iconify.design/logos/salesforce.svg",
    keywords: "salesforce crm sobject api saas",
    summary: "Conector Beta para descubrir SObjects, campos estándar/personalizados y relaciones vía Salesforce Describe API.",
    features: [
      { label: "SObjects y Campos", supported: true },
      { label: "Relaciones", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: ["Connected App OAuth con permiso de lectura de metadatos (Describe).", "Conector en estado Beta."],
    probeConfig: `targets:\n  - id: sf-crm\n    connector: salesforce\n    spec_url: "https://miempresa.my.salesforce.com"\n    password_env: SF_OAUTH_TOKEN`,
    platformSteps: ["Importa objetos CRM y documenta campos PII."],
    securityNotes: "Solo consulta sobjects/describe sin ejecutar SOQL sobre registros de clientes."
  },
  // =========================================================================
  // NUEVOS CONECTORES VALIDADOS EN RL-PROBE
  // =========================================================================
  {
    id: "athena",
    name: "Amazon Athena",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/aws-athena.svg",
    keywords: "athena aws sql s3 lakehouse",
    summary: "Descubrimiento de catálogos, bases de datos y tablas en Amazon Athena sin ejecutar queries de escaneo sobre S3.",
    features: [{ label: "Catálogos y Tablas", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Permisos IAM de solo lectura sobre Athena / Glue Data Catalog."],
    probeConfig: `targets:\n  - id: athena-lake\n    connector: athena\n    service_name: us-east-1`,
    platformSteps: ["Importa bases y tablas desde Panel → Probe Nodes."],
    securityNotes: "Solo consulta metadatos del catálogo sin generar costos de escaneo S3."
  },
  {
    id: "hive",
    name: "Apache Hive",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSlug: "apachehive",
    keywords: "hive hadoop metastore sql warehouse",
    summary: "Introspección de bases de datos, tablas, particiones y columnas desde Hive Metastore / HiveServer2.",
    features: [{ label: "Tablas y Particiones", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Acceso de solo lectura a Hive Metastore o HiveServer2."],
    probeConfig: `targets:\n  - id: hive-dwh\n    connector: hive\n    host: 10.0.16.10\n    port: 10000`,
    platformSteps: ["Sincroniza esquemas Hive en RL Catalog."],
    securityNotes: "Solo ejecuta SHOW TABLES / DESCRIBE."
  },
  {
    id: "vertica",
    name: "Vertica",
    category: "warehouse",
    categoryLabel: "Warehouses & Lakehouse",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 5h5.5l3.5 9.2L15.5 5H21l-7 14h-4L3 5z" fill="#0073E7"/></svg>`,
    keywords: "vertica columnar sql warehouse",
    summary: "Extracción de esquemas, tablas, proyecciones y columnas desde las vistas del sistema v_catalog de Vertica.",
    features: [{ label: "Esquemas y Tablas", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Usuario Vertica con SELECT sobre v_catalog.tables y v_catalog.columns."],
    probeConfig: `targets:\n  - id: vertica-dwh\n    connector: vertica\n    host: 10.0.16.15\n    port: 5433`,
    platformSteps: ["Importa tablas y proyecciones en RL Catalog."],
    securityNotes: "Consulta únicamente v_catalog."
  },
  {
    id: "bigtable",
    name: "Google Cloud Bigtable",
    category: "nosql",
    categoryLabel: "NoSQL, Vector & Cache",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/google-cloud.svg",
    keywords: "bigtable gcp google cloud nosql column-family",
    summary: "Catalogación de instancias, tablas y column families en Google Cloud Bigtable en modo solo lectura.",
    features: [{ label: "Tablas y Column Families", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Permiso roles/bigtable.viewer o acceso al emulador Bigtable."],
    probeConfig: `targets:\n  - id: bigtable-prod\n    connector: bigtable\n    database: mi-instancia`,
    platformSteps: ["Importa tablas y familias de columnas desde Panel."],
    securityNotes: "No lee filas ni rangos de datos."
  },
  {
    id: "sftp",
    name: "SFTP",
    category: "storage",
    categoryLabel: "Storage & Object",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/mdi/folder-lock-outline.svg?color=%23198754",
    keywords: "sftp ssh archivos storage csv parquet",
    summary: "Listado seguro de directorios y metadatos de archivos (nombre, tamaño, fecha) en servidores SFTP.",
    features: [{ label: "Directorios y Archivos", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Usuario SFTP de solo lectura sobre la ruta configurada."],
    probeConfig: `targets:\n  - id: sftp-intercambio\n    connector: sftp\n    host: 10.0.16.20\n    port: 22`,
    platformSteps: ["Sincroniza rutas de archivos hacia RL Catalog."],
    securityNotes: "Solo lista directorios (stat/readdir); nunca descarga archivos."
  },
  {
    id: "glue",
    name: "AWS Glue",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/aws-glue.svg",
    keywords: "glue aws etl jobs catalog pipelines",
    summary: "Descubrimiento de bases de datos, tablas del Data Catalog y jobs ETL en AWS Glue.",
    features: [{ label: "Data Catalog y Jobs", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Permisos IAM glue:GetDatabases, glue:GetTables, glue:GetJobs."],
    probeConfig: `targets:\n  - id: glue-etl\n    connector: glue\n    service_name: us-east-1`,
    platformSteps: ["Importa jobs ETL como Artifacts y tablas como DataSources."],
    securityNotes: "Solo lectura de metadatos vía API."
  },
  {
    id: "nifi",
    name: "Apache NiFi",
    category: "pipeline",
    categoryLabel: "Pipelines & ELT",
    status: "VALIDADO",
    iconSlug: "apachenifi",
    keywords: "nifi flujos pipelines etl process-groups",
    summary: "Inventario de Process Groups, procesadores y conexiones desde la API REST de Apache NiFi.",
    features: [{ label: "Process Groups y Flujos", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Acceso HTTP/HTTPS de lectura a /nifi-api/flow/."],
    probeConfig: `targets:\n  - id: nifi-flows\n    connector: nifi\n    host: 10.0.16.25\n    port: 8080`,
    platformSteps: ["Importa flujos NiFi como Artifacts en el mapa de linaje."],
    securityNotes: "Solo lectura; nunca inicia ni detiene procesadores."
  },
  {
    id: "rill",
    name: "Rill Data",
    category: "bi",
    categoryLabel: "BI & Observabilidad",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="3" y="3" width="18" height="18" rx="4" fill="#3B82F6"/><path d="M7 16V8h4.5a3 3 0 0 1 0 6H9.5l3 2H7z" fill="#FFFFFF"/></svg>`,
    keywords: "rill bi dashboards metrics duckdb",
    summary: "Descubrimiento de modelos, métricas y dashboards publicados en Rill Data.",
    features: [{ label: "Modelos y Dashboards", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Acceso HTTP a la API de Rill."],
    probeConfig: `targets:\n  - id: rill-bi\n    connector: rill\n    host: 10.0.16.30\n    port: 9009`,
    platformSteps: ["Sincroniza dashboards Rill en RL Catalog."],
    securityNotes: "Solo lectura de metadatos."
  },
  {
    id: "kinesis",
    name: "Amazon Kinesis",
    category: "messaging",
    categoryLabel: "Mensajería & Streaming",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/aws-kinesis.svg",
    keywords: "kinesis aws streams mensajeria eventos",
    summary: "Listado de Data Streams, shards y configuración de retención en Amazon Kinesis.",
    features: [{ label: "Streams y Shards", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Permisos IAM kinesis:ListStreams y kinesis:DescribeStreamSummary."],
    probeConfig: `targets:\n  - id: kinesis-events\n    connector: kinesis\n    service_name: us-east-1`,
    platformSteps: ["Importa streams en RL Catalog."],
    securityNotes: "Nunca ejecuta GetRecords ni lee eventos del stream."
  },
  {
    id: "pubsub",
    name: "Google Cloud Pub/Sub",
    category: "messaging",
    categoryLabel: "Mensajería & Streaming",
    status: "VALIDADO",
    iconUrl: "https://api.iconify.design/logos/google-cloud.svg",
    keywords: "pubsub gcp google cloud topics subscriptions",
    summary: "Inventario de tópicos y suscripciones en Google Cloud Pub/Sub.",
    features: [{ label: "Tópicos y Suscripciones", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Rol roles/pubsub.viewer en el proyecto GCP."],
    probeConfig: `targets:\n  - id: pubsub-bus\n    connector: pubsub\n    database: mi-proyecto-gcp`,
    platformSteps: ["Sincroniza tópicos y suscripciones desde Panel."],
    securityNotes: "No consume mensajes de las suscripciones."
  },
  {
    id: "sagemaker",
    name: "Amazon SageMaker",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 2l8 4.5v11L12 22l-8-4.5v-11L12 2z" fill="#10B981"/><circle cx="12" cy="12" r="3.5" fill="#FFFFFF"/><path d="M12 5v3.5M12 15.5V19M5.5 8.5l3 1.7M15.5 13.8l3 1.7M18.5 8.5l-3 1.7M8.5 13.8l-3 1.7" stroke="#FFFFFF" stroke-width="1.5"/></svg>`,
    keywords: "sagemaker aws ml modelos ia endpoints",
    summary: "Catalogación de modelos, endpoints y Model Packages en Amazon SageMaker para gobierno IA.",
    features: [{ label: "Modelos y Endpoints", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Permisos IAM sagemaker:ListModels y sagemaker:ListEndpoints."],
    probeConfig: `targets:\n  - id: sagemaker-ml\n    connector: sagemaker\n    service_name: us-east-1`,
    platformSteps: ["Importa modelos SageMaker y completa su Model Card."],
    securityNotes: "No invoca endpoints de inferencia."
  },
  {
    id: "amundsen",
    name: "Amundsen",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSvg: `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="12" cy="12" r="9" fill="#6366F1"/><path d="M12 6l4.5 11h-2.3l-1-2.6H9.8l-1 2.6H6.5L11 6h1zm-.5 3.3l-1.2 3.3h2.4l-1.2-3.3z" fill="#FFFFFF"/></svg>`,
    keywords: "amundsen metadata catalogo federado",
    summary: "Ingesta federada de tablas y metadatos publicados en catálogos Amundsen.",
    features: [{ label: "Metadatos Federados", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Acceso HTTP al servicio de metadatos de Amundsen."],
    probeConfig: `targets:\n  - id: amundsen-meta\n    connector: amundsen\n    host: 10.0.16.40\n    port: 5000`,
    platformSteps: ["Sincroniza activos federados en RL Catalog."],
    securityNotes: "Solo lectura vía API de metadatos."
  },
  {
    id: "atlas",
    name: "Apache Atlas",
    category: "ai",
    categoryLabel: "APIs, Agentes & IA",
    status: "VALIDADO",
    iconSlug: "apache",
    keywords: "atlas apache metadata hadoop linaje",
    summary: "Sincronización de entidades, clasificaciones y linaje desde Apache Atlas REST API.",
    features: [{ label: "Entidades y Linaje", supported: true }, { label: "100% Read-Only", supported: true }],
    requirements: ["Usuario Apache Atlas de solo lectura sobre /api/atlas/v2/."],
    probeConfig: `targets:\n  - id: atlas-meta\n    connector: atlas\n    host: 10.0.16.45\n    port: 21000`,
    platformSteps: ["Importa entidades y clasificaciones hacia RL Catalog."],
    securityNotes: "Solo lectura de API v2."
  }
];
