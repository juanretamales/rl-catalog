"""Idempotent seed for all DataSourceType categories and connector subtypes supported by rl-probe."""

from django.db import transaction

from core.models import DataSourceType


CONNECTOR_ROOT_CATEGORIES = [
    ("database", "Bases de Datos SQL", "Motores relacionales SQL y series temporales.", "bi-database", 10),
    ("warehouse", "Warehouses & Lakehouse", "Data Warehouses analíticos y Lakehouses.", "bi-layers", 20),
    ("nosql", "NoSQL, Vector & Cache", "Motores documentales, grafos, clave-valor y búsqueda.", "bi-hdd-stack", 30),
    ("storage", "Storage & Object Storage", "Buckets en la nube y almacenamiento de archivos.", "bi-bucket", 40),
    ("pipeline", "Pipelines & Orquestación", "Orquestadores ETL/ELT, DAGs y linaje.", "bi-diagram-3", 50),
    ("bi_dashboard", "BI y Dashboards", "Herramientas de visualización y tableros analíticos.", "bi-bar-chart", 60),
    ("observability", "Observabilidad y Métricas", "Métricas, logs, trazas y alertas operativas.", "bi-activity", 70),
    ("streaming", "Mensajería y Streaming", "Brokers de eventos, tópicos y colas.", "bi-broadcast", 80),
    ("catalog_external", "Catálogos y SaaS", "Catálogos federados externos y plataformas SaaS.", "bi-collection", 95),
]


CONNECTOR_SUBTYPES = [
    # Bases de Datos SQL
    ("postgresql", "PostgreSQL", "database", "bi-database", 11),
    ("mysql", "MySQL / MariaDB", "database", "bi-database", 12),
    ("oracle", "Oracle Database", "database", "bi-database", 13),
    ("sqlserver", "SQL Server", "database", "bi-database", 14),
    ("sqlite", "SQLite", "database", "bi-database", 15),
    ("duckdb", "DuckDB", "database", "bi-database", 16),
    ("clickhouse", "ClickHouse", "database", "bi-database", 17),
    ("trino", "Trino", "database", "bi-database", 18),
    ("questdb", "QuestDB", "database", "bi-database", 19),
    ("influxdb", "InfluxDB", "database", "bi-database", 20),
    # Warehouses & Lakehouse
    ("iceberg", "Apache Iceberg", "warehouse", "bi-layers", 21),
    ("bigquery", "Google BigQuery", "warehouse", "bi-layers", 22),
    ("snowflake", "Snowflake", "warehouse", "bi-layers", 23),
    ("databricks", "Databricks", "warehouse", "bi-layers", 24),
    ("ducklake", "DuckLake", "warehouse", "bi-layers", 25),
    ("databend", "Databend", "warehouse", "bi-layers", 26),
    ("dremio", "Dremio", "warehouse", "bi-layers", 27),
    ("druid", "Apache Druid", "warehouse", "bi-layers", 28),
    ("pinot", "Apache Pinot", "warehouse", "bi-layers", 29),
    ("athena", "Amazon Athena", "warehouse", "bi-layers", 30),
    ("hive", "Apache Hive", "warehouse", "bi-layers", 31),
    ("vertica", "Vertica", "warehouse", "bi-layers", 32),
    # NoSQL, Vector & Cache
    ("mongodb", "MongoDB", "nosql", "bi-hdd-stack", 31),
    ("redis", "Redis", "nosql", "bi-hdd-stack", 32),
    ("qdrant", "Qdrant", "nosql", "bi-hdd-stack", 33),
    ("neo4j", "Neo4j", "nosql", "bi-hdd-stack", 34),
    ("cassandra", "Apache Cassandra", "nosql", "bi-hdd-stack", 35),
    ("opensearch", "OpenSearch", "nosql", "bi-hdd-stack", 36),
    ("dynamodb", "Amazon DynamoDB", "nosql", "bi-hdd-stack", 37),
    ("couchbase", "Couchbase", "nosql", "bi-hdd-stack", 38),
    ("solr", "Apache Solr", "nosql", "bi-hdd-stack", 39),
    ("bigtable", "Google Cloud Bigtable", "nosql", "bi-hdd-stack", 40),
    # Storage
    ("s3", "Amazon S3 / MinIO", "storage", "bi-bucket", 41),
    ("gcs", "Google Cloud Storage", "storage", "bi-bucket", 42),
    ("azure-blob", "Azure Blob Storage", "storage", "bi-bucket", 43),
    ("sftp", "SFTP", "storage", "bi-bucket", 44),
    # Pipelines & Orquestación
    ("prefect", "Prefect", "pipeline", "bi-diagram-3", 51),
    ("airflow", "Apache Airflow", "pipeline", "bi-diagram-3", 52),
    ("dbt", "dbt", "pipeline", "bi-diagram-3", 53),
    ("celery", "Celery", "pipeline", "bi-diagram-3", 54),
    ("dagster", "Dagster", "pipeline", "bi-diagram-3", 55),
    ("flink", "Apache Flink", "pipeline", "bi-diagram-3", 56),
    ("openlineage", "OpenLineage", "pipeline", "bi-diagram-3", 57),
    ("glue", "AWS Glue", "pipeline", "bi-diagram-3", 58),
    ("nifi", "Apache NiFi", "pipeline", "bi-diagram-3", 59),
    # BI & Dashboards
    ("superset", "Apache Superset", "bi_dashboard", "bi-bar-chart", 61),
    ("metabase", "Metabase", "bi_dashboard", "bi-bar-chart", 62),
    ("powerbi", "Power BI", "bi_dashboard", "bi-bar-chart", 63),
    ("tableau", "Tableau", "bi_dashboard", "bi-bar-chart", 64),
    ("looker", "Looker", "bi_dashboard", "bi-bar-chart", 65),
    ("lightdash", "Lightdash", "bi_dashboard", "bi-bar-chart", 66),
    ("redash", "Redash", "bi_dashboard", "bi-bar-chart", 67),
    ("rill", "Rill Data", "bi_dashboard", "bi-bar-chart", 68),
    # Observabilidad
    ("grafana", "Grafana", "observability", "bi-activity", 71),
    ("prometheus", "Prometheus", "observability", "bi-activity", 72),
    ("loki", "Grafana Loki", "observability", "bi-activity", 73),
    ("jaeger", "Jaeger Tracing", "observability", "bi-activity", 74),
    ("alertmanager", "Alertmanager", "observability", "bi-activity", 75),
    ("mimir", "Grafana Mimir", "observability", "bi-activity", 76),
    ("pyroscope", "Grafana Pyroscope", "observability", "bi-activity", 77),
    ("tempo", "Grafana Tempo", "observability", "bi-activity", 78),
    ("graphite", "Graphite", "observability", "bi-activity", 79),
    # Streaming & Mensajería
    ("kafka", "Apache Kafka", "streaming", "bi-broadcast", 81),
    ("kafkaconnect", "Kafka Connect", "streaming", "bi-broadcast", 82),
    ("rabbitmq", "RabbitMQ", "streaming", "bi-broadcast", 83),
    ("nats", "NATS / JetStream", "streaming", "bi-broadcast", 84),
    ("kinesis", "Amazon Kinesis", "streaming", "bi-broadcast", 85),
    ("pubsub", "Google Cloud Pub/Sub", "streaming", "bi-broadcast", 86),
    # Catálogos y SaaS
    ("amundsen", "Amundsen", "catalog_external", "bi-collection", 96),
    ("atlas", "Apache Atlas", "catalog_external", "bi-collection", 97),
    ("salesforce", "Salesforce", "catalog_external", "bi-collection", 98),
]


@transaction.atomic
def seed_connector_types() -> dict:
    """Siembra de forma idempotente las categorías padre y los DataSourceType de conectores rl-probe."""
    parents = {}
    roots_created = 0
    subtypes_created = 0

    for code, name, desc, icon, order in CONNECTOR_ROOT_CATEGORIES:
        obj, created = DataSourceType.objects.update_or_create(
            code=code,
            defaults={
                "name": name,
                "description": desc,
                "icon": icon,
                "sort_order": order,
                "is_active": True,
            },
        )
        parents[code] = obj
        if created:
            roots_created += 1

    for code, name, parent_code, icon, order in CONNECTOR_SUBTYPES:
        _, created = DataSourceType.objects.update_or_create(
            code=code,
            defaults={
                "parent": parents[parent_code],
                "name": name,
                "description": f"Conector Read-Only {name} (rl-probe).",
                "icon": icon,
                "sort_order": order,
                "is_active": True,
            },
        )
        if created:
            subtypes_created += 1

    return {
        "roots_created": roots_created,
        "subtypes_created": subtypes_created,
        "total_subtypes": len(CONNECTOR_SUBTYPES),
    }
