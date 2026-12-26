window.RL_CONNECTORS = [
  {
    id: "postgresql",
    name: "PostgreSQL",
    category: "db",
    categoryLabel: "Base de Datos · SQL",
    status: "CERTIFICADO",
    summary: "Introspección completa de esquemas, tablas, vistas, claves primarias/foráneas, comentarios DDL y estadísticas nativas desde pg_catalog.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "Comentarios DDL", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario PostgreSQL dedicado de solo lectura (ej. rl_probe_ro).",
      "Permiso USAGE sobre los esquemas a catalogar y acceso de lectura a pg_catalog / information_schema.",
      "Conectividad de red únicamente desde el host donde corre rl-probe hacia el puerto 5432."
    ],
    probeConfig: `targets:
  pg-produccion:
    type: postgresql
    dsn: "postgres://rl_probe_ro:\${PG_PASSWORD}@10.0.1.25:5432/core_db?sslmode=require"
    include_schemas: ["public", "analytics"]
    exclude_schemas: ["pg_catalog", "information_schema"]`,
    platformSteps: [
      "Registra o vincula tu nodo rl-probe en Panel → Probe Nodes (/panel/probenodes/).",
      "En la vista Explore del nodo, selecciona el target pg-produccion.",
      "Ejecuta la sincronización inicial para importar DataSources, Structures y Fields con reconciliación SemVer."
    ],
    securityNotes: "Las credenciales viven exclusivamente en config.yaml o variables de entorno del host del Probe. Django nunca almacena la contraseña ni abre conexión directa al puerto 5432."
  },
  {
    id: "mysql",
    name: "MySQL / MariaDB",
    category: "db",
    categoryLabel: "Base de Datos · SQL",
    status: "CERTIFICADO",
    summary: "Extracción de metadatos desde information_schema, relaciones referenciales, índices y estimación de filas sin consultas pesadas.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "Comentarios DDL", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario MySQL/MariaDB con privilegio mínimo SELECT sobre information_schema y las bases objetivo (sin INSERT/UPDATE/DELETE/DDL).",
      "Acceso local desde rl-probe al puerto 3306."
    ],
    probeConfig: `targets:
  mysql-erp:
    type: mysql
    dsn: "rl_probe_ro:\${MYSQL_PASSWORD}@tcp(10.0.2.15:3306)/erp_db?parseTime=true"
    include_schemas: ["erp_db"]`,
    platformSteps: [
      "Asegura que el target mysql-erp esté listado en allowed_sources del Probe.",
      "Desde Panel → Probe Nodes, explora e importa las tablas y vistas detectadas.",
      "Asigna Data Owners, visibilidad (IOR/RSI/RES) y glosario de negocio."
    ],
    securityNotes: "El conector obtiene table_rows y data_length directamente de information_schema.tables, evitando escaneos completos sobre tablas transaccionales."
  },
  {
    id: "oracle",
    name: "Oracle Database",
    category: "db",
    categoryLabel: "Base de Datos · SQL",
    status: "CERTIFICADO",
    summary: "Driver nativo en Go (sin InstantClient pesado) para extraer esquemas, tablas, vistas, restricciones y usuarios autorizados.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "Comentarios DDL", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Cuenta Oracle con rol CONNECT / CREATE SESSION y SELECT sobre ALL_TABLES, ALL_TAB_COLUMNS, ALL_CONSTRAINTS y ALL_VIEWS.",
      "No requiere instalar Oracle InstantClient en el servidor Django."
    ],
    probeConfig: `targets:
  oracle-finanzas:
    type: oracle
    dsn: "oracle://rl_probe_ro:\${ORA_PASSWORD}@10.0.3.10:1521/ORCLPDB1"
    include_schemas: ["FINANZAS", "CONTABILIDAD"]`,
    platformSteps: [
      "Verifica la salud del conector desde Panel → Probe Nodes → Explore.",
      "Importa los esquemas autorizados; las tablas eliminadas posteriormente quedarán preservadas como MISSING_IN_SOURCE.",
      "Revisa conflictos de esquema en /panel/conflicts/ si existen cambios DDL."
    ],
    securityNotes: "Respeta estrictamente effectiveScope para evitar exponer esquemas internos del sistema (SYS, SYSTEM)."
  },
  {
    id: "sqlserver",
    name: "Microsoft SQL Server",
    category: "db",
    categoryLabel: "Base de Datos · SQL",
    status: "CERTIFICADO",
    summary: "Catálogo de tablas, vistas, múltiples esquemas, tipos de datos y relaciones referenciales desde vistas del sistema sys.*",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "PK / FK y Linaje", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "Comentarios DDL", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Login SQL Server o Windows Auth con VIEW DEFINITION y lectura sobre sys.tables, sys.columns y sys.foreign_keys.",
      "Conectividad desde rl-probe al puerto 1433."
    ],
    probeConfig: `targets:
  mssql-dw:
    type: sqlserver
    dsn: "sqlserver://rl_probe_ro:\${MSSQL_PASSWORD}@10.0.4.20:1433?database=AdventureWorksDW"
    include_schemas: ["dbo", "sales"]`,
    platformSteps: [
      "Ejecuta el enrollment del Probe y habilita el target mssql-dw.",
      "Importa las estructuras y valida el linaje automático generado por llaves foráneas.",
      "Configura alertas de salud o frescura en el panel de observabilidad."
    ],
    securityNotes: "Las consultas de volumetría leen particiones y metadatos de sys.dm_db_partition_stats sin bloquear filas."
  },
  {
    id: "mongodb",
    name: "MongoDB",
    category: "nosql",
    categoryLabel: "NoSQL · Documentos",
    status: "CERTIFICADO",
    summary: "Inferencia de esquema sobre colecciones JSON/BSON mediante muestreo acotado y seguro de solo lectura.",
    features: [
      { label: "Colecciones y Campos", supported: true },
      { label: "Muestreo Acotado", supported: true },
      { label: "Volumetría Nativa", supported: true },
      { label: "PK / FK Relacional", supported: false },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Usuario MongoDB con rol read únicamente sobre la base de datos objetivo.",
      "URI estándar mongodb:// o mongodb+srv:// accesible desde rl-probe."
    ],
    probeConfig: `targets:
  mongo-eventos:
    type: mongodb
    dsn: "mongodb://rl_probe_ro:\${MONGO_PASSWORD}@10.0.5.12:27017/eventos?authSource=admin"
    sample_size: 100`,
    platformSteps: [
      "Sincroniza el target mongo-eventos desde Panel → Probe Nodes.",
      "Revisa los campos inferidos en la pestaña Estructuras de la ficha del DataSource.",
      "Documenta los atributos JSON críticos con descripciones de negocio."
    ],
    securityNotes: "El muestreo acotado inspecciona únicamente nombres y tipos de campo para construir el esquema, sin persistir documentos de negocio en la BD central."
  },
  {
    id: "pgvector",
    name: "pgvector",
    category: "nosql",
    categoryLabel: "Vector Store · Embeddings",
    status: "CERTIFICADO",
    summary: "Detección especializada de columnas vectoriales (vector, halfvec, sparsevec) en PostgreSQL para documentar índices y pipelines RAG.",
    features: [
      { label: "Columnas Vectoriales", supported: true },
      { label: "Dimensiones e Índices", supported: true },
      { label: "Linaje hacia RAG/IA", supported: true },
      { label: "Volumetría sin COUNT(*)", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Base PostgreSQL con extensión vector instalada.",
      "Mismos permisos Read-Only que el conector PostgreSQL estándar."
    ],
    probeConfig: `targets:
  rag-vectors:
    type: pgvector
    dsn: "postgres://rl_probe_ro:\${PG_PASSWORD}@10.0.1.30:5432/rag_db?sslmode=require"
    include_schemas: ["embeddings"]`,
    platformSteps: [
      "Importa el Vector Store y clasifícalo con la taxonomía IA (modalidad, riesgo EU AI Act).",
      "Vincula el origen documental y los pipelines RAG mediante Artifacts en el Mapa Estelar.",
      "Controla el acceso al índice vectorial mediante ServiceDesk."
    ],
    securityNotes: "Nunca extrae los vectores ni el texto embebido; solo cataloga la estructura, dimensión y metadatos de gobernanza."
  },
  {
    id: "declarative_sql",
    name: "Declarative SQL (YAML)",
    category: "db",
    categoryLabel: "Base de Datos · Extensible",
    status: "CERTIFICADO",
    summary: "Conector genérico configurable vía YAML para motores SQL estándar (SQLite, ClickHouse, etc.) sin escribir código Go adicional.",
    features: [
      { label: "Esquemas y Tablas", supported: true },
      { label: "Queries en YAML", supported: true },
      { label: "Cero Código Go", supported: true },
      { label: "Volumetría Configurable", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Driver SQL compatible y credenciales de solo lectura en el host de rl-probe.",
      "Definición de queries SELECT para tablas, columnas y estadísticas en config.yaml."
    ],
    probeConfig: `targets:
  sqlite-local:
    type: declarative_sql
    driver: sqlite3
    dsn: "file:/data/analytics.db?mode=ro"
    queries:
      tables: "SELECT name AS table_name, type AS table_type FROM sqlite_master WHERE type IN ('table','view')"`,
    platformSteps: [
      "Configura el bloque queries en config.yaml del Probe.",
      "Prueba la extracción desde Panel → Probe Nodes → Explore.",
      "Importa el catálogo normalizado igual que cualquier conector nativo."
    ],
    securityNotes: "Las consultas definidas son validadas bajo política Read-Only y ejecutadas con timeouts locales."
  },
  {
    id: "openapi",
    name: "OpenAPI / Swagger",
    category: "other",
    categoryLabel: "Otra Fuente · API REST",
    status: "CERTIFICADO",
    summary: "Catalogación automática de endpoints REST, métodos HTTP, parámetros y esquemas JSON desde especificaciones OpenAPI 3.x / Swagger.",
    features: [
      { label: "Endpoints y Métodos", supported: true },
      { label: "Esquemas Request/Response", supported: true },
      { label: "Diagrama API Interactivo", supported: true },
      { label: "Sin Tráfico Productivo", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "URL interna accesible desde rl-probe al documento openapi.json / swagger.yaml (o ruta de archivo local).",
      "No requiere credenciales de consumo de la API si el contrato es accesible en red privada."
    ],
    probeConfig: `targets:
  api-pagos:
    type: openapi
    spec_url: "http://10.0.8.5:8080/api/schema/"`,
    platformSteps: [
      "Sincroniza el target api-pagos desde Panel → Probe Nodes.",
      "Visualiza cada endpoint como DataSourceStructure y sus campos en la ficha técnica.",
      "Conecta la API con las bases de datos que la respaldan en el Mapa Estelar de Linaje."
    ],
    securityNotes: "Solo lee el documento de especificación; jamás invoca endpoints transaccionales de la API."
  },
  {
    id: "mcp",
    name: "Servidores MCP",
    category: "other",
    categoryLabel: "Otra Fuente · Agentes IA",
    status: "CERTIFICADO",
    summary: "Descubre servidores Model Context Protocol (MCP) y cataloga sus herramientas invocables vía JSON-RPC tools/list sin ejecutarlas.",
    features: [
      { label: "Catálogo de Tools", supported: true },
      { label: "Esquemas de Parámetros", supported: true },
      { label: "Linaje Agente → Datos", supported: true },
      { label: "Sin Ejecución de Tools", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Endpoint HTTP/SSE del servidor MCP accesible desde rl-probe.",
      "Soporte del método JSON-RPC estándar tools/list."
    ],
    probeConfig: `targets:
  mcp-soporte:
    type: mcp
    endpoint: "http://10.0.9.40:9000/mcp"`,
    platformSteps: [
      "Importa el servidor MCP como DataSource de tipo mcp_server.",
      "Revisa las herramientas descubiertas, sus argumentos JSON Schema y asigna responsables (Human Oversight).",
      "Asocia los DataSources que cada herramienta consulta para trazar el linaje de agentes IA."
    ],
    securityNotes: "Únicamente invoca tools/list para inspección de capacidades; nunca ejecuta tools/call."
  },
  {
    id: "mlflow",
    name: "MLflow Model Registry",
    category: "ai",
    categoryLabel: "Otra Fuente · Modelos IA",
    status: "CERTIFICADO",
    summary: "Sincroniza modelos registrados en MLflow, versiones, stages (Staging/Production), tags y metadatos para gobierno y cumplimiento EU AI Act.",
    features: [
      { label: "Modelos y Versiones", supported: true },
      { label: "Stages y Tags", supported: true },
      { label: "Model Cards & EU AI Act", supported: true },
      { label: "Linaje Datos → Modelo", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Tracking / Registry URI de MLflow accesible desde rl-probe.",
      "Token de solo lectura si el servidor MLflow requiere autenticación."
    ],
    probeConfig: `targets:
  mlflow-corp:
    type: mlflow
    tracking_uri: "http://10.0.10.12:5000"`,
    platformSteps: [
      "Importa los modelos registrados en RL Catalog.",
      "Completa la plantilla Model Card y clasifica el nivel de riesgo EU AI Act.",
      "Vincula datasets de entrenamiento mediante Artifacts de tipo ML_TRAINING."
    ],
    securityNotes: "Solo lee metadatos del registro; no descarga artefactos binarios ni pesos del modelo."
  },
  {
    id: "ollama",
    name: "Ollama",
    category: "ai",
    categoryLabel: "Otra Fuente · IA Local",
    status: "CERTIFICADO",
    summary: "Inventario de LLMs desplegados en infraestructura local/on-premise con familia, cuantización, tamaño y parámetros.",
    features: [
      { label: "Modelos Locales", supported: true },
      { label: "Familia y Cuantización", supported: true },
      { label: "Taxonomía Local / On-Prem", supported: true },
      { label: "Sin Prompts ni Inferencia", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "API HTTP de Ollama accesible desde rl-probe (ej. puerto 11434).",
      "Acceso de lectura al endpoint /api/tags y /api/show."
    ],
    probeConfig: `targets:
  ollama-gpu-01:
    type: ollama
    base_url: "http://10.0.11.5:11434"`,
    platformSteps: [
      "Sincroniza el nodo Ollama para inventariar los modelos activos en tu GPU local.",
      "Asigna modalidad LOCAL_ON_PREM y responsable técnico.",
      "Relaciona los modelos con sus aplicaciones consumidoras en el mapa de linaje."
    ],
    securityNotes: "No envía prompts ni ejecuta generación de texto (/api/generate); solo consulta metadatos de modelos cargados."
  },
  {
    id: "openai_compat",
    name: "OpenAI Compatible",
    category: "ai",
    categoryLabel: "Otra Fuente · Gateway IA",
    status: "CERTIFICADO",
    summary: "Descubre modelos expuestos detrás de gateways compatibles con el estándar OpenAI (vLLM, LiteLLM, proxies corporativos).",
    features: [
      { label: "Catálogo /v1/models", supported: true },
      { label: "Gateways vLLM / LiteLLM", supported: true },
      { label: "Gobernanza Nube / Híbrido", supported: true },
      { label: "Sin Consumo de Tokens", supported: true },
      { label: "100% Read-Only", supported: true }
    ],
    requirements: [
      "Base URL del gateway compatible con OpenAI.",
      "API Key con permiso mínimo de listado (/v1/models) almacenada localmente en el host del Probe."
    ],
    probeConfig: `targets:
  litellm-gateway:
    type: openai_compat
    base_url: "https://llm-gateway.internal/v1"
    api_key_env: "LITELLM_RO_KEY"`,
    platformSteps: [
      "Registra el gateway en config.yaml referenciando la API Key por variable de entorno.",
      "Importa los modelos disponibles y documenta casos de uso permitidos y restricciones.",
      "Habilita solicitudes de acceso mediante ServiceDesk para equipos internos."
    ],
    securityNotes: "Solo consulta GET /v1/models; nunca realiza llamadas a /v1/chat/completions ni consume cuota de inferencia."
  }
];
