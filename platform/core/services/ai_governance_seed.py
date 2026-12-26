from django.db import transaction

from core.models import (
    Classification,
    ClassificationOption,
    DataSourceType,
    GovernanceRole,
)

MODEL_CARD_TEMPLATE_MD = """## Model Card / Dataset Sheet

### 1. Propósito previsto y casos de uso
- **Descripción general:** 
- **Usuarios / consumidores previstos:** 
- **Dominio o proceso de negocio:** 

### 2. Uso fuera de alcance y limitaciones
- **Usos prohibidos o no recomendados:** 
- **Limitaciones conocidas:** 

### 3. Datos de entrenamiento, fine-tuning o grounding (RAG)
- **Fuentes de datos:** 
- **Periodo / cobertura temporal:** 
- **Consideraciones de privacidad o PII:** 

### 4. Evaluación, métricas y sesgos
- **Métricas de desempeño (accuracy, F1, latencia, etc.):** 
- **Riesgos y sesgos identificados:** 
- **Mitigaciones aplicadas:** 

### 5. Gobernanza y Supervisión Humana (EU AI Act / ISO 42001)
- **Nivel de riesgo:** 
- **Mecanismo de supervisión humana (Art. 14):** 
- **Frecuencia de revisión / monitoreo:** 
"""


AI_DATASOURCE_TYPES = [
    {
        "code": "ai_model",
        "name": "Modelo de IA / LLM",
        "description": "Modelos de Machine Learning o Large Language Models registrados.",
        "icon": "bi-cpu",
        "sort_order": 10,
    },
    {
        "code": "ai_volume",
        "name": "Volumen / Corpus IA",
        "description": "Volúmenes y corpus documentales no estructurados para RAG o fine-tuning.",
        "icon": "bi-folder2-open",
        "sort_order": 20,
    },
    {
        "code": "vector_store",
        "name": "Vector Store",
        "description": "Bases e índices vectoriales (pgvector, Qdrant, Milvus, Pinecone).",
        "icon": "bi-diagram-3",
        "sort_order": 30,
    },
    {
        "code": "feature_store",
        "name": "Feature Store",
        "description": "Tablas y conjuntos de features para entrenamiento e inferencia ML.",
        "icon": "bi-sliders",
        "sort_order": 40,
    },
    {
        "code": "mcp_server",
        "name": "Servidor MCP / Tools",
        "description": "Servidores Model Context Protocol (MCP) y catálogos de herramientas para agentes.",
        "icon": "bi-plug",
        "sort_order": 50,
    },
]


AI_CLASSIFICATIONS = [
    {
        "code": "AI_DEPLOYMENT_MODE",
        "name": "Modalidad de Despliegue",
        "description": "Modalidad de infraestructura y residencia donde opera el activo de IA.",
        "is_multivalue": False,
        "sort_order": 100,
        "options": [
            ("LOCAL_ON_PREM", "Local / On-Premise", 10),
            ("CLOUD_SAAS", "Nube / SaaS", 20),
            ("HYBRID", "Híbrido", 30),
        ],
    },
    {
        "code": "AI_PROVIDER",
        "name": "Proveedor de IA",
        "description": "Proveedor tecnológico o plataforma base del modelo o servicio de IA.",
        "is_multivalue": False,
        "sort_order": 110,
        "options": [
            ("OPENAI", "OpenAI", 10),
            ("ANTHROPIC", "Anthropic", 20),
            ("GOOGLE_GEMINI", "Google (Gemini / Vertex AI)", 30),
            ("AZURE_OPENAI", "Azure OpenAI", 40),
            ("AWS_BEDROCK", "AWS Bedrock", 50),
            ("OLLAMA_SELF_HOSTED", "Ollama / Self-Hosted", 60),
            ("MLFLOW_INTERNAL", "MLflow Interno", 70),
            ("HUGGINGFACE", "HuggingFace", 80),
        ],
    },
    {
        "code": "EU_AI_ACT_RISK",
        "name": "Nivel de Riesgo (EU AI Act)",
        "description": "Clasificación de nivel de riesgo regulatorio según EU AI Act.",
        "is_multivalue": False,
        "sort_order": 120,
        "options": [
            ("MINIMAL", "Mínimo", 10),
            ("LIMITED", "Limitado", 20),
            ("HIGH", "Alto Riesgo", 30),
            ("PROHIBITED", "Prohibido", 40),
        ],
    },
]


AI_GOVERNANCE_ROLES = [
    {
        "code": "AI_OWNER",
        "name": "AI Owner",
        "description": "Responsable de negocio y cumplimiento del sistema o modelo de IA.",
    },
    {
        "code": "MODEL_STEWARD",
        "name": "Model Steward",
        "description": "Responsable técnico de calidad, evaluación, deriva y ciclo de vida del modelo.",
    },
    {
        "code": "HUMAN_OVERSIGHT",
        "name": "Human Oversight (Art. 14 EU AI Act)",
        "description": "Responsable de supervisión humana efectiva e intervención según Art. 14 del EU AI Act.",
    },
]


@transaction.atomic
def seed_ai_governance() -> dict:
    """
    Siembra de forma idempotente la taxonomía de catálogo y gobernanza de IA:
    - DataSourceType padre 'Inteligencia Artificial' (`ai`) y sus 5 subtipos.
    - Clasificaciones y opciones para Modalidad de Despliegue, Proveedor de IA y Nivel de Riesgo (EU AI Act).
    - Roles de gobernanza IA (`AI Owner`, `Model Steward`, `Human Oversight (Art. 14 EU AI Act)`).
    """
    summary = {
        "datasource_types_created": 0,
        "classifications_created": 0,
        "classification_options_created": 0,
        "governance_roles_created": 0,
    }

    ai_parent, parent_created = DataSourceType.objects.update_or_create(
        code="ai",
        defaults={
            "name": "Inteligencia Artificial",
            "description": "Activos de Inteligencia Artificial, modelos, corpus vectoriales y herramientas MCP.",
            "icon": "bi-robot",
            "sort_order": 90,
            "is_active": True,
        },
    )
    if parent_created:
        summary["datasource_types_created"] += 1

    for child in AI_DATASOURCE_TYPES:
        _, created = DataSourceType.objects.update_or_create(
            code=child["code"],
            defaults={
                "parent": ai_parent,
                "name": child["name"],
                "description": child["description"],
                "icon": child["icon"],
                "sort_order": child["sort_order"],
                "is_active": True,
            },
        )
        if created:
            summary["datasource_types_created"] += 1

    for cls_def in AI_CLASSIFICATIONS:
        classification, cls_created = Classification.objects.update_or_create(
            code=cls_def["code"],
            defaults={
                "name": cls_def["name"],
                "description": cls_def["description"],
                "is_multivalue": cls_def["is_multivalue"],
                "status": Classification.Status.ACTIVE,
                "is_public": True,
                "sort_order": cls_def["sort_order"],
            },
        )
        if cls_created:
            summary["classifications_created"] += 1

        for opt_code, opt_name, opt_order in cls_def["options"]:
            _, opt_created = ClassificationOption.objects.update_or_create(
                classification=classification,
                code=opt_code,
                defaults={
                    "name": opt_name,
                    "status": ClassificationOption.Status.ACTIVE,
                    "sort_order": opt_order,
                },
            )
            if opt_created:
                summary["classification_options_created"] += 1

    for role_def in AI_GOVERNANCE_ROLES:
        _, role_created = GovernanceRole.objects.update_or_create(
            code=role_def["code"],
            defaults={
                "name": role_def["name"],
                "description": role_def["description"],
            },
        )
        if role_created:
            summary["governance_roles_created"] += 1

    return summary
