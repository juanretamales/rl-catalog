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
    iconSlug: "oracle",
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
    iconSlug: "microsoftsqlserver",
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
    status: "BETA",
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
    status: "BETA",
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
    status: "BETA",
    iconSlug: "amazondynamodb",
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
    iconSlug: "amazons3",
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
    iconSlug: "microsoftazure",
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
    status: "BETA",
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
    iconSlug: "dbt",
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
    status: "BETA",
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
    status: "BETA",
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
    iconSlug: "powerbi",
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
    iconSlug: "tableau",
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
  }
];
