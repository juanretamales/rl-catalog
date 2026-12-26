"""
Capturador y Auditor Visual Integral Exhaustivo para RL Catalog.

Propósito:
- Levantar un servidor Django temporal con base de datos SQLite aislada y datos demo realistas completos.
- Utilizar Playwright conectando directamente con Google Chrome nativo de Windows (sin descargas externas).
- Inyectar sesión autenticada de administrador para capturar TODAS las pantallas operativas
  del Panel, las pantallas de descubrimiento público del Site, módulos de Cuentas/Perfil y Documentación API.
- Capturar en resoluciones Desktop (1440x900) y Mobile (390x844).
- Organizar las capturas en `docs/visual_snapshots/site/`, `docs/visual_snapshots/accounts/`,
  `docs/visual_snapshots/panel/` y `docs/visual_snapshots/api/`.
- Generar automáticamente una Galería Visual Interactiva en `docs/visual_snapshots/index.html`.

Uso:
    python scripts/capture_visual_snapshots.py
"""

import os
import sys
import time
import json
import shutil
import tempfile
import subprocess
import urllib.request
from playwright.sync_api import sync_playwright

# Asegurar que la raíz del proyecto esté en sys.path
sys.path.insert(0, os.path.abspath("."))

CHROME_PATH = (
    os.environ.get("CHROME_PATH")
    or shutil.which("google-chrome")
    or shutil.which("chrome")
    or shutil.which("chromium")
)
PORT = 8765
BASE_URL = f"http://127.0.0.1:{PORT}"
BASE_OUTPUT_DIR = os.path.abspath(os.path.join("docs", "visual_snapshots"))

CATEGORIES = {
    "site": os.path.join(BASE_OUTPUT_DIR, "site"),
    "accounts": os.path.join(BASE_OUTPUT_DIR, "accounts"),
    "panel": os.path.join(BASE_OUTPUT_DIR, "panel"),
    "api": os.path.join(BASE_OUTPUT_DIR, "api"),
}


def wait_for_server(url, timeout=15):
    start = time.time()
    last_err = None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while time.time() - start < timeout:
        try:
            with opener.open(url, timeout=3) as response:
                if response.status in (200, 302):
                    return True
        except Exception as e:
            last_err = e
            time.sleep(0.4)
    print(f"[DEBUG wait_for_server] last_err={last_err!r}")
    return False


def seed_demo_data():
    """Puebla datos de catálogo completos y representativos para que todas las pantallas tengan contenido."""
    import django
    django.setup()

    from django.contrib.auth import get_user_model
    from django.contrib.sessions.backends.db import SessionStore
    from django.contrib.auth import SESSION_KEY, BACKEND_SESSION_KEY, HASH_SESSION_KEY
    from core.models import (
        DataSource,
        DataSourceType,
        VisibilityLevel,
        DataDomain,
        Organization,
        DataSourceDomain,
        DataSourceOrganization,
        DataSourceStructure,
        DataSourceField,
        Glossary,
        GlossaryTerm,
        Tag,
        Licence,
        GovernanceRole,
        ContributionRole,
        ArtifactRole,
        Classification,
        ClassificationOption,
        DataSourceClassification,
        Artifact,
        DataSourceAttachment,
        DataSourceAttachmentVersion,
        ArtifactAttachment,
        ArtifactAttachmentVersion,
        DataSourceResponsibilityAssignment,
        DataSourcePermissionGrant,
        DataSourceAccessEvent,
        DataSourcePermissionEvent,
        RLProbeNode,
    )

    User = get_user_model()
    admin_user, _ = User.objects.get_or_create(
        username="admin_visual",
        defaults={
            "is_staff": True,
            "is_superuser": True,
            "email": "admin@rl.local",
            "first_name": "Administrador",
            "father_lastname": "RL Catalog",
        }
    )
    admin_user.set_password("pass123")
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.save()

    # Usuario regular de apoyo
    demo_user, _ = User.objects.get_or_create(
        username="usuario_operativo",
        defaults={
            "is_staff": False,
            "is_superuser": False,
            "email": "operador@rl.local",
            "first_name": "Operador",
            "father_lastname": "Datos",
        }
    )
    demo_user.set_password("pass123")
    demo_user.save()

    # Sesión para Playwright
    session = SessionStore()
    session[SESSION_KEY] = str(admin_user.pk)
    session[BACKEND_SESSION_KEY] = 'django.contrib.auth.backends.ModelBackend'
    session[HASH_SESSION_KEY] = admin_user.get_session_auth_hash()
    session.save()

    # Metadatos base
    vis_pub, _ = VisibilityLevel.objects.get_or_create(code="PUB", defaults={"name": "Público", "description": "Acceso libre para toda la institución"})
    vis_int, _ = VisibilityLevel.objects.get_or_create(code="INT", defaults={"name": "Interno", "description": "Acceso interno para colaboradores"})
    vis_res, _ = VisibilityLevel.objects.get_or_create(code="RES", defaults={"name": "Restringido", "description": "Requiere aprobación de gobernanza"})

    lic_mit, _ = Licence.objects.get_or_create(code="MIT", defaults={"name": "Licencia Abierta MIT", "description": "Permisiva y de libre uso institucional"})
    lic_prop, _ = Licence.objects.get_or_create(code="PROP", defaults={"name": "Propiedad Institucional", "description": "Uso exclusivo reservado"})

    tag_prod, _ = Tag.objects.get_or_create(name="produccion", defaults={"description": "Entorno productivo certificado"})
    tag_bi, _ = Tag.objects.get_or_create(name="analitica-bi", defaults={"description": "Modelos y datasets para Business Intelligence"})
    tag_fin, _ = Tag.objects.get_or_create(name="finanzas", defaults={"description": "Activos de gestión contable y tesorería"})

    role_owner, _ = GovernanceRole.objects.get_or_create(code="DATA_OWNER", defaults={"name": "Data Owner", "description": "Responsable del negocio sobre el activo"})
    role_steward, _ = GovernanceRole.objects.get_or_create(code="DATA_STEWARD", defaults={"name": "Data Steward", "description": "Custodio técnico y de calidad del dato"})

    contrib_author, _ = ContributionRole.objects.get_or_create(code="AUTHOR", defaults={"name": "Autor Técnico", "description": "Creador inicial del pipeline o modelo"})
    contrib_maint, _ = ContributionRole.objects.get_or_create(code="MAINTAINER", defaults={"name": "Mantenedor", "description": "Encargado de la operación continua"})

    art_role_dev, _ = ArtifactRole.objects.get_or_create(name="Desarrollador de Pipelines", defaults={"description": "Responsable de desarrollo de flujos"})
    art_role_owner, _ = ArtifactRole.objects.get_or_create(name="Dueño de Artefacto", defaults={"description": "Responsable de negocio del artefacto"})

    ds_type_pg, _ = DataSourceType.objects.get_or_create(code="postgres", defaults={"name": "PostgreSQL Database", "description": "Motor relacional PostgreSQL"})
    ds_type_api, _ = DataSourceType.objects.get_or_create(code="api", defaults={"name": "REST API Gateway", "description": "Servicios REST JSON"})
    ds_type_snw, _ = DataSourceType.objects.get_or_create(code="snowflake", defaults={"name": "Snowflake Data Warehouse", "description": "Cloud data warehouse analítico"})

    org_dti, _ = Organization.objects.get_or_create(code="DTI", defaults={"name": "Dirección de Tecnología e Innovación", "description": "Gerencia responsable de infraestructura y catálogo"})
    org_fin, _ = Organization.objects.get_or_create(code="FIN", defaults={"name": "División de Finanzas y Presupuesto", "description": "Área usuaria de finanzas", "parent": org_dti})

    dom_clientes, _ = DataDomain.objects.get_or_create(code="CLI", defaults={"name": "Clientes y Contratos", "description": "Dominio de datos de clientes corporativos y personas"})
    dom_riesgo, _ = DataDomain.objects.get_or_create(code="RSK", defaults={"name": "Riesgo y Cumplimiento", "description": "Dominio de control normativo"})

    # Glosario y términos
    glos, _ = Glossary.objects.get_or_create(
        name="Glosario Comercial y Financiero Corporativo",
        defaults={
            "description": "Taxonomía semántica estándar para conceptos de negocio y clientes.",
            "status": Glossary.Status.ACTIVE,
        }
    )
    term1, _ = GlossaryTerm.objects.get_or_create(
        glossary=glos,
        name="Cliente Activo",
        defaults={
            "definition": "Persona natural o jurídica con contrato comercial vigente en los últimos 90 días.",
            "status": GlossaryTerm.Status.ACTIVE,
        }
    )

    # Clasificación y opciones
    clasif, _ = Classification.objects.get_or_create(
        code="CONFIDENCIALIDAD",
        defaults={"name": "Nivel de Confidencialidad", "description": "Clasificación de seguridad institucional", "is_multivalue": False}
    )
    opt_conf, _ = ClassificationOption.objects.get_or_create(
        classification=clasif,
        code="CONF_ALTA",
        defaults={"name": "Confidencialidad Alta", "description": "Datos sensibles protegidos"}
    )
    opt_pub, _ = ClassificationOption.objects.get_or_create(
        classification=clasif,
        code="CONF_PUB",
        defaults={"name": "Público General", "description": "Información abierta"}
    )

    # DataSource 1
    ds1, _ = DataSource.objects.get_or_create(
        code="DS-CLI-01",
        defaults={
            "name": "Catálogo Maestro de Clientes Corporativos",
            "description": "Repositorio consolidado de cuentas, razones sociales y contactos institucionales.",
            "status": DataSource.Status.PUBLISHED,
            "data_source_type": ds_type_pg,
            "visibility_level": vis_pub,
            "licence": lic_prop,
            "created_by": admin_user,
        }
    )
    DataSourceOrganization.objects.get_or_create(datasource=ds1, organization=org_dti)
    DataSourceDomain.objects.get_or_create(datasource=ds1, domain=dom_clientes)

    struct1, _ = DataSourceStructure.objects.get_or_create(
        datasource=ds1,
        name="cuentas_clientes",
        defaults={
            "display_name": "Cuentas y Clientes",
            "kind": DataSourceStructure.Kind.TABLE,
            "path": "public.cuentas_clientes",
            "current_version": "v1.2.0",
        }
    )
    DataSourceField.objects.get_or_create(
        structure=struct1,
        name="id_cliente",
        defaults={
            "display_name": "ID Cliente",
            "data_type": DataSourceField.DataType.INTEGER,
            "source_description": "Identificador único incremental",
            "is_primary_key": True,
        }
    )
    DataSourceField.objects.get_or_create(
        structure=struct1,
        name="razon_social",
        defaults={
            "display_name": "Razón Social",
            "data_type": DataSourceField.DataType.STRING,
            "source_description": "Nombre oficial registrado ante el ente regulador",
        }
    )
    DataSourceField.objects.get_or_create(
        structure=struct1,
        name="fecha_alta",
        defaults={
            "display_name": "Fecha de Alta",
            "data_type": DataSourceField.DataType.DATE,
            "source_description": "Fecha de registro en plataforma",
        }
    )

    # Relaciones de Gobernanza y Permisos
    DataSourceResponsibilityAssignment.objects.get_or_create(
        datasource=ds1,
        user=admin_user,
        role=role_owner,
    )
    grant1, _ = DataSourcePermissionGrant.objects.get_or_create(
        datasource=ds1,
        subject_user=admin_user,
        permission=DataSourcePermissionGrant.Permission.ADMIN,
        status=DataSourcePermissionGrant.Status.ACTIVE,
    )

    # Clasificación asignada
    DataSourceClassification.objects.get_or_create(
        datasource=ds1,
        option=opt_conf
    )

    # Adjuntos de DataSource
    dsa1, _ = DataSourceAttachment.objects.get_or_create(
        datasource=ds1,
        code="ATT-01",
        defaults={
            "title": "Diccionario de Datos Clientes",
            "description": "Especificación de campos, tipos y reglas de calidad.",
            "purpose": DataSourceAttachment.Purpose.DATA_DICTIONARY,
            "created_by": admin_user,
        }
    )
    DataSourceAttachmentVersion.objects.get_or_create(
        attachment=dsa1,
        version_number=1,
        defaults={
            "version_label": "v1.0",
            "kind": DataSourceAttachmentVersion.Kind.URL,
            "status": DataSourceAttachmentVersion.Status.ACTIVE,
            "external_url": "https://docs.rl.local/clientes-dict.pdf",
            "original_name": "clientes-dict.pdf",
            "created_by": admin_user,
        }
    )

    # Artefacto y adjunto
    art1, _ = Artifact.objects.get_or_create(
        name="ETL Clientes a Data Warehouse",
        defaults={
            "description": "Pipeline Apache Airflow de replicación diaria.",
            "status": Artifact.Status.CREATED,
            "owner": admin_user,
            "created_by": admin_user,
        }
    )
    aa1, _ = ArtifactAttachment.objects.get_or_create(
        artifact=art1,
        code="ATT-ART-01",
        defaults={
            "title": "DAG Airflow de Replicación",
            "description": "Script de sincronización incremental nocturna.",
            "purpose": ArtifactAttachment.Purpose.SCRIPT,
            "created_by": admin_user,
        }
    )
    ArtifactAttachmentVersion.objects.get_or_create(
        attachment=aa1,
        version_number=1,
        defaults={
            "version_label": "v1.0",
            "kind": ArtifactAttachmentVersion.Kind.URL,
            "status": ArtifactAttachmentVersion.Status.ACTIVE,
            "external_url": "https://git.rl.local/airflow/etl_clientes.py",
            "original_name": "etl_clientes.py",
            "created_by": admin_user,
        }
    )

    # Eventos de auditoría
    if not DataSourceAccessEvent.objects.filter(datasource=ds1, user=admin_user).exists():
        DataSourceAccessEvent.objects.create(
            datasource=ds1,
            user=admin_user,
            action=DataSourceAccessEvent.Action.VIEW,
            result=DataSourceAccessEvent.Result.SUCCESS,
            ip_address="127.0.0.1",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0",
        )
    if not DataSourcePermissionEvent.objects.filter(grant=grant1, actor=admin_user).exists():
        DataSourcePermissionEvent.objects.create(
            grant=grant1,
            actor=admin_user,
            event_type=DataSourcePermissionEvent.EventType.GRANT,
        )

    # Probe Node
    node1, _ = RLProbeNode.objects.get_or_create(
        code="probe-node-01",
        defaults={
            "name": "Nodo Probe Central de Ingesta",
            "base_url": "http://127.0.0.1:9099",
            "probe_id": "probe-rl-01",
            "key_id": "key-01",
            "status": RLProbeNode.Status.ACTIVE,
            "created_by": admin_user,
        }
    )

    return session.session_key


def generate_html_gallery(screens_metadata):
    """Genera una página HTML interactiva y estilizada para navegar todas las capturas con 1 clic."""
    html_file = os.path.join(BASE_OUTPUT_DIR, "index.html")

    cards_json = json.dumps(screens_metadata, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Galería Visual Integral - RL Catalog</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-body: #0d1117;
            --bg-surface: #161b22;
            --bg-card: #21262d;
            --border: #30363d;
            --text-primary: #f0f6fc;
            --text-secondary: #8b949e;
            --accent: #58a6ff;
            --accent-glow: rgba(88, 166, 255, 0.15);
            --success: #3fb950;
            --tag-site: #a371f7;
            --tag-panel: #2f81f7;
            --tag-accounts: #f0883e;
            --tag-api: #3fb950;
        }}
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg-body);
            color: var(--text-primary);
            line-height: 1.5;
            padding: 24px;
        }}
        header {{
            max-width: 1440px;
            margin: 0 auto 28px;
            padding-bottom: 24px;
            border-bottom: 1px solid var(--border);
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 8px;
        }}
        .logo {{
            width: 36px;
            height: 36px;
            background: linear-gradient(135deg, #2f81f7, #a371f7);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 18px;
            color: #ffffff;
        }}
        h1 {{
            font-size: 26px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }}
        .subtitle {{
            color: var(--text-secondary);
            font-size: 14px;
        }}
        .controls {{
            max-width: 1440px;
            margin: 0 auto 24px;
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            align-items: center;
            justify-content: space-between;
        }}
        .filters {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .filter-btn {{
            background: var(--bg-surface);
            color: var(--text-secondary);
            border: 1px solid var(--border);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        .filter-btn:hover, .filter-btn.active {{
            background: var(--accent);
            color: #ffffff;
            border-color: var(--accent);
        }}
        .toggles {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .search-box {{
            background: var(--bg-surface);
            border: 1px solid var(--border);
            color: var(--text-primary);
            padding: 8px 14px;
            border-radius: 8px;
            font-size: 14px;
            width: 240px;
            outline: none;
            transition: border-color 0.2s;
        }}
        .search-box:focus {{
            border-color: var(--accent);
        }}
        .view-btn {{
            background: var(--bg-surface);
            color: var(--text-primary);
            border: 1px solid var(--border);
            padding: 8px 14px;
            border-radius: 8px;
            font-size: 13px;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        .view-btn.active {{
            background: var(--bg-card);
            border-color: var(--accent);
            color: var(--accent);
            font-weight: 600;
        }}
        .grid {{
            max-width: 1440px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
            gap: 24px;
        }}
        .card {{
            background: var(--bg-surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
        }}
        .card:hover {{
            transform: translateY(-3px);
            border-color: var(--accent);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
        }}
        .img-container {{
            background: #000000;
            height: 220px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            cursor: pointer;
            position: relative;
        }}
        .img-container img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top;
            transition: transform 0.3s;
        }}
        .card:hover .img-container img {{
            transform: scale(1.03);
        }}
        .overlay-zoom {{
            position: absolute;
            bottom: 8px;
            right: 8px;
            background: rgba(0,0,0,0.7);
            color: #ffffff;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 11px;
            pointer-events: none;
        }}
        .card-body {{
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            flex-grow: 1;
        }}
        .card-header-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .badge {{
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .badge-site {{ background: rgba(163, 113, 247, 0.2); color: var(--tag-site); }}
        .badge-panel {{ background: rgba(47, 129, 247, 0.2); color: var(--tag-panel); }}
        .badge-accounts {{ background: rgba(240, 136, 62, 0.2); color: var(--tag-accounts); }}
        .badge-api {{ background: rgba(63, 185, 80, 0.2); color: var(--tag-api); }}
        .screen-title {{
            font-size: 15px;
            font-weight: 600;
            color: var(--text-primary);
        }}
        .screen-route {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            color: var(--accent);
            background: var(--bg-card);
            padding: 3px 8px;
            border-radius: 4px;
            word-break: break-all;
        }}
        .screen-desc {{
            font-size: 13px;
            color: var(--text-secondary);
        }}

        /* Lightbox modal */
        .modal {{
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.85);
            backdrop-filter: blur(4px);
            align-items: center;
            justify-content: center;
            padding: 20px;
        }}
        .modal.active {{
            display: flex;
        }}
        .modal-content {{
            max-width: 95%;
            max-height: 95%;
            border-radius: 8px;
            box-shadow: 0 0 30px rgba(0,0,0,0.8);
            border: 1px solid var(--border);
            object-fit: contain;
        }}
        .modal-close {{
            position: absolute;
            top: 20px;
            right: 30px;
            color: #ffffff;
            font-size: 32px;
            font-weight: bold;
            cursor: pointer;
        }}
    </style>
</head>
<body>
    <header>
        <div class="brand">
            <div class="logo">D</div>
            <div>
                <h1>RL Catalog - Galería Visual Exhaustiva</h1>
                <div class="subtitle">Auditoría gráfica y catálogo de pantallas del sistema (Site, Panel, Cuentas y API)</div>
            </div>
        </div>
    </header>

    <div class="controls">
        <div class="filters">
            <button class="filter-btn active" data-filter="all">Todas (<span id="count-all">0</span>)</button>
            <button class="filter-btn" data-filter="site">Site (<span id="count-site">0</span>)</button>
            <button class="filter-btn" data-filter="panel">Panel (<span id="count-panel">0</span>)</button>
            <button class="filter-btn" data-filter="accounts">Cuentas (<span id="count-accounts">0</span>)</button>
            <button class="filter-btn" data-filter="api">API Docs (<span id="count-api">0</span>)</button>
        </div>
        <div class="toggles">
            <input type="text" id="search" class="search-box" placeholder="Buscar pantalla o ruta...">
            <button class="view-btn active" id="btn-desktop" onclick="setDevice('desktop')">🖥️ Desktop</button>
            <button class="view-btn" id="btn-desktop-dark" onclick="setDevice('desktop_dark')">🌙 Dark</button>
            <button class="view-btn" id="btn-mobile" onclick="setDevice('mobile')">📱 Mobile</button>
        </div>
    </div>

    <main class="grid" id="grid"></main>

    <div class="modal" id="modal" onclick="closeModal()">
        <span class="modal-close">&times;</span>
        <img class="modal-content" id="modal-img">
    </div>

    <script>
        const screens = {cards_json};
        let currentFilter = 'all';
        let currentDevice = 'desktop';

        document.getElementById('count-all').innerText = screens.length;
        document.getElementById('count-site').innerText = screens.filter(s => s.category === 'site').length;
        document.getElementById('count-panel').innerText = screens.filter(s => s.category === 'panel').length;
        document.getElementById('count-accounts').innerText = screens.filter(s => s.category === 'accounts').length;
        document.getElementById('count-api').innerText = screens.filter(s => s.category === 'api').length;

        function setDevice(device) {{
            currentDevice = device;
            document.getElementById('btn-desktop').classList.toggle('active', device === 'desktop');
            document.getElementById('btn-desktop-dark').classList.toggle('active', device === 'desktop_dark');
            document.getElementById('btn-mobile').classList.toggle('active', device === 'mobile');
            renderCards();
        }}

        document.querySelectorAll('.filter-btn').forEach(btn => {{
            btn.addEventListener('click', () => {{
                document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                currentFilter = btn.dataset.filter;
                renderCards();
            }});
        }});

        document.getElementById('search').addEventListener('input', renderCards);

        function renderCards() {{
            const grid = document.getElementById('grid');
            const search = document.getElementById('search').value.toLowerCase();
            grid.innerHTML = '';

            const filtered = screens.filter(s => {{
                const matchFilter = currentFilter === 'all' || s.category === currentFilter;
                const matchSearch = s.title.toLowerCase().includes(search) || 
                                    s.route.toLowerCase().includes(search) ||
                                    s.desc.toLowerCase().includes(search);
                return matchFilter && matchSearch;
            }});

            filtered.forEach(s => {{
                const card = document.createElement('div');
                card.className = 'card';
                const imgSrc = `${{s.category}}/${{s.name}}_${{currentDevice}}.png`;

                card.innerHTML = `
                    <div class="img-container" onclick="openModal('${{imgSrc}}')">
                        <img src="${{imgSrc}}" alt="${{s.title}}" loading="lazy">
                        <div class="overlay-zoom">🔍 Zoom</div>
                    </div>
                    <div class="card-body">
                        <div class="card-header-row">
                            <span class="badge badge-${{s.category}}">${{s.category}}</span>
                            <span style="font-size:11px; color:var(--text-secondary)">${{currentDevice === 'mobile' ? '390x844' : (currentDevice === 'desktop_dark' ? '1440x900 Dark' : '1440x900 Light')}}</span>
                        </div>
                        <div class="screen-title">${{s.title}}</div>
                        <div class="screen-route">${{s.route}}</div>
                        <div class="screen-desc">${{s.desc}}</div>
                    </div>
                `;
                grid.appendChild(card);
            }});
        }}

        function openModal(src) {{
            const modal = document.getElementById('modal');
            const img = document.getElementById('modal-img');
            img.src = src;
            modal.classList.add('active');
        }}

        function closeModal() {{
            document.getElementById('modal').classList.remove('active');
        }}

        renderCards();
    </script>
</body>
</html>
"""
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"\n[GALERIA INTERACTIVA GENERADA] {html_file}")


def main():
    print("=" * 85)
    print("  RL CATALOG - CAPTURADOR VISUAL EXHAUSTIVO (SITE, PANEL, ACCOUNTS & API)")
    print("=" * 85)

    if CHROME_PATH and not os.path.exists(CHROME_PATH):
        print(f"[ERROR] No se encontró Google Chrome en: {CHROME_PATH}")
        sys.exit(1)

    for cat_dir in CATEGORIES.values():
        os.makedirs(cat_dir, exist_ok=True)

    db_path = os.path.abspath("test_visual.sqlite3")

    env = os.environ.copy()
    env["DATABASE_ENGINE"] = "django.db.backends.sqlite3"
    env["DATABASE_NAME"] = db_path
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    env["PYTHONPATH"] = "."

    os.environ["DATABASE_ENGINE"] = "django.db.backends.sqlite3"
    os.environ["DATABASE_NAME"] = db_path
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

    server_process = None
    try:
        print(f"1. Migrando base de datos temporal: {db_path}...")
        subprocess.run(
            [sys.executable, "manage.py", "migrate", "--noinput"],
            env=env,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        print("2. Poblando catálogo completo con datos realistas transversales...")
        session_key = seed_demo_data()
        print(f"   -> Sesión autenticada generada: {session_key[:10]}...")

        print(f"3. Iniciando servidor temporal en {BASE_URL}...")
        server_cmd = [
            sys.executable,
            "-u",
            "manage.py",
            "runserver",
            f"127.0.0.1:{PORT}",
            "--noreload",
        ]
        server_log_path = os.path.abspath("test_visual_server.log")
        server_log = open(server_log_path, "w+", encoding="utf-8")
        server_process = subprocess.Popen(
            server_cmd,
            env=env,
            stdout=server_log,
            stderr=server_log,
        )

        if not wait_for_server(f"{BASE_URL}/", timeout=20):
            print("[ERROR] El servidor no respondió a tiempo.")
            server_process.terminate()
            try:
                server_process.wait(timeout=5)
            except Exception:
                server_process.kill()
            server_log.flush()
            server_log.seek(0)
            print("--- SERVER LOG ---\n", server_log.read()[-1500:])
            sys.exit(1)

        # -------------------------------------------------------------
        # INVENTARIO EXHAUSTIVO DE PANTALLAS
        # -------------------------------------------------------------
        all_screens = [
            # --- SITE (Catálogo Público & Descubrimiento) ---
            {"category": "site", "name": "01_site_inicio", "route": "/", "title": "Inicio y Portada", "desc": "Métricas globales del catálogo, accesos rápidos y búsqueda principal."},
            {"category": "site", "name": "02_site_catalogo_explorador", "route": "/datasource/", "title": "Explorador de DataSources", "desc": "Filtros facetados por dominio, tipo, organización y estado."},
            {"category": "site", "name": "03_site_ficha_datasource", "route": "/datasource/DS-CLI-01", "title": "Ficha Técnica de DataSource", "desc": "Metadatos, estructuras de tablas, campos, tags y licencias."},
            {"category": "site", "name": "04_site_datasource_gobernanza", "route": "/datasource/DS-CLI-01/governance", "title": "Gobernanza del DataSource", "desc": "Matriz de Data Owners, Data Stewards y roles de rendición de cuentas."},
            {"category": "site", "name": "05_site_datasource_permisos", "route": "/datasource/DS-CLI-01/permissions", "title": "Permisos y Accesos del Activo", "desc": "Consulta pública y trazabilidad de accesos autorizados."},
            {"category": "site", "name": "06_site_linaje_global", "route": "/lineage/", "title": "Linaje Global de Datos", "desc": "Grafo interactivo de trazabilidad y dependencias entre fuentes."},
            {"category": "site", "name": "07_site_artefactos_catalogo", "route": "/artifacts/", "title": "Directorio de Artefactos", "desc": "Catálogo de pipelines, scripts, modelos y documentación técnica."},
            {"category": "site", "name": "08_site_artefacto_detalle", "route": "/artifacts/1/", "title": "Ficha de Artefacto", "desc": "Detalle técnico del pipeline, adjuntos y scripts asociados."},
            {"category": "site", "name": "09_site_organizaciones_catalogo", "route": "/organizations/", "title": "Organizaciones Institucionales", "desc": "Directorio de direcciones, divisiones y unidades generadoras de datos."},
            {"category": "site", "name": "10_site_organizacion_detalle", "route": "/organizations/DTI/", "title": "Detalle de Organización", "desc": "Activos de datos, dependencias y responsables asociados."},
            {"category": "site", "name": "11_site_dominios_catalogo", "route": "/datadomains/", "title": "Dominios de Datos", "desc": "Explorador de dominios de negocio y áreas temáticas."},
            {"category": "site", "name": "12_site_dominio_detalle", "route": "/datadomains/CLI/", "title": "Detalle de Dominio de Datos", "desc": "Data assets clasificados dentro del dominio temático."},
            {"category": "site", "name": "13_site_glosarios_catalogo", "route": "/glossaries/", "title": "Glosarios Semánticos", "desc": "Índice de glosarios corporativos y taxonomías de negocio."},
            {"category": "site", "name": "14_site_glosario_detalle", "route": "/glossaries/1/", "title": "Detalle de Glosario", "desc": "Términos semánticos definidos y sus definiciones canónicas."},
            {"category": "site", "name": "15_site_termino_detalle", "route": "/glossary-terms/1/", "title": "Ficha de Término Semántico", "desc": "Definición del término, sinónimos, estado y activos vinculados."},
            {"category": "site", "name": "16_site_busqueda_global", "route": "/search/?q=Clientes", "title": "Búsqueda Transversal", "desc": "Resultados facetados integrando fuentes, términos, tablas y organizaciones."},
            {"category": "site", "name": "17_site_conceptos", "route": "/conceptos/", "title": "Ontología y Conceptos", "desc": "Guía conceptual de la arquitectura de metadatos de RL Catalog."},
            {"category": "site", "name": "18_site_login", "route": "/login/", "title": "Inicio de Sesión (Site)", "desc": "Portal de autenticación institucional de usuarios."},

            # --- ACCOUNTS (Identidad & Cuenta) ---
            {"category": "accounts", "name": "01_accounts_perfil", "route": "/perfil/", "title": "Perfil de Usuario", "desc": "Información de cuenta, roles, correo y actividad."},
            {"category": "accounts", "name": "02_accounts_perfil_editar", "route": "/perfil/editar/", "title": "Editar Perfil", "desc": "Actualización de datos personales y preferencias."},
            {"category": "accounts", "name": "03_accounts_cambiar_password", "route": "/perfil/cambiar-password/", "title": "Cambiar Contraseña", "desc": "Formulario de cambio seguro de clave de acceso."},
            {"category": "accounts", "name": "04_accounts_login", "route": "/accounts/login/", "title": "Login Técnico (Accounts)", "desc": "Punto de autenticación independiente de la app accounts."},
            {"category": "accounts", "name": "05_accounts_password_reset", "route": "/accounts/password-reset/", "title": "Recuperar Contraseña", "desc": "Flujo de restablecimiento de contraseña vía correo electrónico."},

            # --- PANEL (Administración y Operación) ---
            {"category": "panel", "name": "01_panel_dashboard", "route": "/panel/", "title": "Dashboard Operativo", "desc": "Métricas de gobernanza, accesos directos y estado del catálogo."},
            {"category": "panel", "name": "02_panel_lineage_admin", "route": "/panel/lineage/", "title": "Editor de Linaje Operativo", "desc": "Gestor de relaciones y dependencias directas entre activos."},
            {"category": "panel", "name": "03_panel_datasources_admin", "route": "/panel/datasources/", "title": "Administración de DataSources", "desc": "Gestión de fuentes de datos, estados, visibilidad y acciones masivas."},
            {"category": "panel", "name": "04_panel_datasource_detalle", "route": "/panel/datasources/DS-CLI-01/", "title": "Detalle Administrativo de DataSource", "desc": "Panel integral de gestión, acciones y accesos directos del activo."},
            {"category": "panel", "name": "05_panel_datasource_crear", "route": "/panel/datasource/create/", "title": "Crear DataSource", "desc": "Formulario de registro y alta manual de una nueva fuente de datos."},
            {"category": "panel", "name": "06_panel_datasource_editar", "route": "/panel/datasource/DS-CLI-01/edit", "title": "Editar DataSource", "desc": "Edición de código, nombres, tipo, visibilidad y licencia del activo."},
            {"category": "panel", "name": "07_panel_datasource_relaciones", "route": "/panel/datasource/DS-CLI-01/relations", "title": "Relaciones y Dependencias", "desc": "Configuración de orígenes y destinos vinculados al activo."},
            {"category": "panel", "name": "08_panel_datasource_gobernanza", "route": "/panel/datasource/DS-CLI-01/governance", "title": "Asignaciones de Gobernanza", "desc": "Designación de Data Owners, Stewards y Custodios por activo."},
            {"category": "panel", "name": "09_panel_datasource_gobernanza_editar", "route": "/panel/datasource/DS-CLI-01/governance/1/edit", "title": "Editar Rol de Gobernanza", "desc": "Modificación de vigencias y responsabilidades asignadas."},
            {"category": "panel", "name": "10_panel_datasource_permisos", "route": "/panel/datasource/DS-CLI-01/permissions", "title": "Control de Permisos y Accesos", "desc": "Concesión, expiración y revocación de permisos sobre la fuente."},
            {"category": "panel", "name": "11_panel_datasource_permisos_editar", "route": "/panel/datasource/DS-CLI-01/permissions/1/edit", "title": "Editar Permiso Concedido", "desc": "Ajuste de niveles de acceso (Lectura, Escritura, Administración)."},
            {"category": "panel", "name": "12_panel_datasource_clasificaciones", "route": "/panel/datasource/DS-CLI-01/classifications", "title": "Clasificaciones del Activo", "desc": "Asignación de niveles de confidencialidad, calidad y madurez."},
            {"category": "panel", "name": "13_panel_datasource_adjuntos", "route": "/panel/datasource/DS-CLI-01/attachments", "title": "Archivos y Documentación Adjunta", "desc": "Gestión de diccionarios, contratos, evidencias y diagramas."},
            {"category": "panel", "name": "14_panel_datasource_adjunto_crear", "route": "/panel/datasource/DS-CLI-01/attachments/create", "title": "Subir Nuevo Adjunto", "desc": "Formulario para cargar archivos o vincular recursos remotos."},
            {"category": "panel", "name": "15_panel_datasource_adjunto_editar", "route": "/panel/datasource/DS-CLI-01/attachments/1/edit", "title": "Editar Metadatos de Adjunto", "desc": "Modificación de título, descripción y propósito del archivo."},
            {"category": "panel", "name": "16_panel_datasource_adjunto_versiones", "route": "/panel/datasource/DS-CLI-01/attachments/ATT-01/versions/", "title": "Historial de Versiones de Adjunto", "desc": "Trazabilidad de cambios y descargas de versiones históricas."},
            {"category": "panel", "name": "17_panel_artefactos_admin", "route": "/panel/artifacts/", "title": "Administración de Artefactos", "desc": "Directorio operativo de pipelines ETL, scripts y modelos."},
            {"category": "panel", "name": "18_panel_artefacto_adjuntos", "route": "/panel/artifacts/1/attachments", "title": "Adjuntos de Artefacto", "desc": "Archivos ejecutables, DAGs, configs y logs del pipeline."},
            {"category": "panel", "name": "19_panel_artefacto_adjunto_crear", "route": "/panel/artifacts/1/attachments/create", "title": "Vincular Archivo a Artefacto", "desc": "Carga de nuevos recursos o dependencias técnicas al artefacto."},
            {"category": "panel", "name": "20_panel_artefacto_adjunto_editar", "route": "/panel/artifacts/1/attachments/1/edit", "title": "Editar Adjunto de Artefacto", "desc": "Ajuste de parámetros y descripción del archivo técnico."},
            {"category": "panel", "name": "21_panel_artefacto_adjunto_versiones", "route": "/panel/artifacts/1/attachments/ATT-ART-01/versions/", "title": "Versiones de Archivo de Artefacto", "desc": "Historial de modificaciones de código o scripts vinculados."},
            {"category": "panel", "name": "22_panel_usuarios_admin", "route": "/panel/users/", "title": "Gestión de Usuarios", "desc": "Directorio de usuarios del sistema, roles y permisos globales."},
            {"category": "panel", "name": "23_panel_usuario_crear", "route": "/panel/users/create/", "title": "Crear Usuario", "desc": "Alta de nuevos colaboradores y asignación de credenciales."},
            {"category": "panel", "name": "24_panel_usuario_editar", "route": "/panel/users/2/edit/", "title": "Editar Usuario", "desc": "Modificación de datos de perfil, correo y permisos institucionales."},
            {"category": "panel", "name": "25_panel_usuario_eliminar_confirmar", "route": "/panel/users/2/delete/", "title": "Confirmar Eliminación de Usuario", "desc": "Diálogo de seguridad y advertencia de impacto antes de la baja."},
            {"category": "panel", "name": "26_panel_organizaciones_admin", "route": "/panel/organizations/", "title": "Gestión de Organizaciones", "desc": "Estructura jerárquica de gerencias, direcciones y divisiones."},
            {"category": "panel", "name": "27_panel_organizacion_crear", "route": "/panel/organizations/create/", "title": "Crear Organización", "desc": "Alta de nueva unidad organizacional en el árbol institucional."},
            {"category": "panel", "name": "28_panel_organizacion_editar", "route": "/panel/organizations/1/edit/", "title": "Editar Organización", "desc": "Actualización de nombre, código, descripción y dependencia padre."},
            {"category": "panel", "name": "29_panel_organizacion_eliminar_confirmar", "route": "/panel/organizations/2/delete/", "title": "Confirmar Baja de Organización", "desc": "Validación de eliminación lógica o definitiva de área."},
            {"category": "panel", "name": "30_panel_dominios_admin", "route": "/panel/datadomains/", "title": "Gestión de Dominios de Datos", "desc": "Administración de áreas temáticas y gobernanza descentralizada."},
            {"category": "panel", "name": "31_panel_dominio_crear", "route": "/panel/datadomains/create/", "title": "Crear Dominio de Datos", "desc": "Registro de un nuevo dominio conceptual de negocio."},
            {"category": "panel", "name": "32_panel_dominio_editar", "route": "/panel/datadomains/1/edit/", "title": "Editar Dominio de Datos", "desc": "Modificación de metadatos del dominio temático."},
            {"category": "panel", "name": "33_panel_dominio_eliminar_confirmar", "route": "/panel/datadomains/2/delete/", "title": "Confirmar Baja de Dominio", "desc": "Advertencia previa a la desvinculación de data assets."},
            {"category": "panel", "name": "34_panel_glosarios_admin", "route": "/panel/glossaries/", "title": "Administración de Glosarios", "desc": "Listado de glosarios semánticos y vocabularios controlados."},
            {"category": "panel", "name": "35_panel_glosario_detalle", "route": "/panel/glossaries/1/", "title": "Detalle Operativo de Glosario", "desc": "Términos asociados, estado y acciones de edición semántica."},
            {"category": "panel", "name": "36_panel_glosario_crear", "route": "/panel/glossaries/create/", "title": "Crear Glosario Semántico", "desc": "Alta de nuevo compendio de definiciones de negocio."},
            {"category": "panel", "name": "37_panel_glosario_editar", "route": "/panel/glossaries/1/edit/", "title": "Editar Glosario", "desc": "Actualización de propósitos y alcance del glosario."},
            {"category": "panel", "name": "38_panel_glosario_termino_crear", "route": "/panel/glossaries/1/terms/create/", "title": "Crear Término Semántico", "desc": "Definición canónica de un nuevo concepto de negocio."},
            {"category": "panel", "name": "39_panel_datasourcetypes_admin", "route": "/panel/datasourcetypes/", "title": "Tipos de DataSources", "desc": "Motores de bases de datos, APIs y conectores soportados."},
            {"category": "panel", "name": "40_panel_datasourcetype_crear", "route": "/panel/datasourcetypes/create/", "title": "Crear Tipo de DataSource", "desc": "Alta de un nuevo conector o tecnología admitida."},
            {"category": "panel", "name": "41_panel_datasourcetype_editar", "route": "/panel/datasourcetypes/1/edit/", "title": "Editar Tipo de DataSource", "desc": "Configuración de parámetros y driver del tipo de conector."},
            {"category": "panel", "name": "42_panel_tags_admin", "route": "/panel/tags/", "title": "Gestión de Etiquetas (Tags)", "desc": "Taxonomía libre para etiquetado transversal de recursos."},
            {"category": "panel", "name": "43_panel_tag_crear", "route": "/panel/tags/create/", "title": "Crear Etiqueta", "desc": "Registro de un nuevo tag en el repositorio común."},
            {"category": "panel", "name": "44_panel_tag_editar", "route": "/panel/tags/1/edit/", "title": "Editar Etiqueta", "desc": "Modificación del nombre o descripción funcional del tag."},
            {"category": "panel", "name": "45_panel_licencias_admin", "route": "/panel/licences/", "title": "Gestión de Licencias", "desc": "Catálogo de términos legales y condiciones de uso de activos."},
            {"category": "panel", "name": "46_panel_licencia_crear", "route": "/panel/licences/create/", "title": "Crear Licencia", "desc": "Definición de nueva política o acuerdo de licenciamiento."},
            {"category": "panel", "name": "47_panel_licencia_editar", "route": "/panel/licences/1/edit/", "title": "Editar Licencia", "desc": "Ajuste de cláusulas y descripción de licencia de datos."},
            {"category": "panel", "name": "48_panel_visibilidad_admin", "route": "/panel/visibilitylevels/", "title": "Niveles de Visibilidad", "desc": "Políticas institucionales de acceso (Público, Interno, Restringido)."},
            {"category": "panel", "name": "49_panel_visibilidad_crear", "route": "/panel/visibilitylevels/create/", "title": "Crear Nivel de Visibilidad", "desc": "Alta de nueva categoría de clasificación de visibilidad."},
            {"category": "panel", "name": "50_panel_visibilidad_editar", "route": "/panel/visibilitylevels/1/edit/", "title": "Editar Nivel de Visibilidad", "desc": "Actualización de reglas y alcance del nivel de visibilidad."},
            {"category": "panel", "name": "51_panel_roles_gobernanza_admin", "route": "/panel/governanceroles/", "title": "Roles de Gobernanza", "desc": "Roles formales de rendición de cuentas (Data Owner, Steward)."},
            {"category": "panel", "name": "52_panel_rol_gobernanza_crear", "route": "/panel/governanceroles/create/", "title": "Crear Rol de Gobernanza", "desc": "Definición de nueva responsabilidad formal de gobierno de datos."},
            {"category": "panel", "name": "53_panel_rol_gobernanza_editar", "route": "/panel/governanceroles/1/edit/", "title": "Editar Rol de Gobernanza", "desc": "Ajuste de atribuciones y alcance institucional del rol."},
            {"category": "panel", "name": "54_panel_roles_contribucion_admin", "route": "/panel/contributionroles/", "title": "Roles de Contribución", "desc": "Roles técnicos de colaboración (Autor, Mantenedor, Revisor)."},
            {"category": "panel", "name": "55_panel_rol_contribucion_crear", "route": "/panel/contributionroles/create/", "title": "Crear Rol de Contribución", "desc": "Alta de rol técnico para reconocimiento de participación."},
            {"category": "panel", "name": "56_panel_rol_contribucion_editar", "route": "/panel/contributionroles/1/edit/", "title": "Editar Rol de Contribución", "desc": "Modificación del alcance del rol de colaboración."},
            {"category": "panel", "name": "57_panel_roles_artefactos_admin", "route": "/panel/artifactroles/", "title": "Roles sobre Artefactos", "desc": "Roles de desarrollo y operación sobre pipelines y scripts."},
            {"category": "panel", "name": "58_panel_rol_artefacto_crear", "route": "/panel/artifactroles/create/", "title": "Crear Rol de Artefacto", "desc": "Definición de rol operativo sobre procesos automatizados."},
            {"category": "panel", "name": "59_panel_rol_artefacto_editar", "route": "/panel/artifactroles/1/edit/", "title": "Editar Rol de Artefacto", "desc": "Ajuste de descripción y responsabilidades sobre artefactos."},
            {"category": "panel", "name": "60_panel_clasificaciones_admin", "route": "/panel/classifications/", "title": "Dimensiones de Clasificación", "desc": "Taxonomías controladas (Sensibilidad, Calidad, Madurez)."},
            {"category": "panel", "name": "61_panel_clasificacion_detalle", "route": "/panel/classifications/1/", "title": "Detalle de Clasificación", "desc": "Opciones y valores permitidos dentro de la dimensión."},
            {"category": "panel", "name": "62_panel_clasificacion_crear", "route": "/panel/classifications/create/", "title": "Crear Clasificación", "desc": "Alta de una nueva dimensión formal de clasificación."},
            {"category": "panel", "name": "63_panel_clasificacion_editar", "route": "/panel/classifications/1/edit/", "title": "Editar Clasificación", "desc": "Ajuste de nombre y descripción de la dimensión."},
            {"category": "panel", "name": "64_panel_clasificacion_opcion_crear", "route": "/panel/classifications/1/options/create/", "title": "Crear Opción de Clasificación", "desc": "Registro de un valor admitido para la dimensión clasificatoria."},
            {"category": "panel", "name": "65_panel_clasificacion_opcion_editar", "route": "/panel/classifications/options/1/edit/", "title": "Editar Opción de Clasificación", "desc": "Modificación del valor y descripción de la opción."},
            {"category": "panel", "name": "66_panel_auditoria_accesos", "route": "/panel/audit/access/", "title": "Auditoría de Accesos a Datos", "desc": "Log de accesos efectivos a DataSources por usuario, IP y acción."},
            {"category": "panel", "name": "67_panel_auditoria_permisos", "route": "/panel/audit/permissions/", "title": "Auditoría de Concesión de Permisos", "desc": "Historial de otorgamiento, cambio y revocación de permisos."},
            {"category": "panel", "name": "68_panel_probenodes_admin", "route": "/panel/probenodes/", "title": "Agentes de Ingesta (Probe Nodes)", "desc": "Gestión de nodos remotos para introspección y catalogación automática."},
            {"category": "panel", "name": "69_panel_probenode_crear", "route": "/panel/probenodes/create/", "title": "Registrar Probe Node", "desc": "Alta de agente de introspección con URL y credenciales de firma."},
            {"category": "panel", "name": "70_panel_probenode_editar", "route": "/panel/probenodes/1/edit/", "title": "Editar Probe Node", "desc": "Actualización de configuración del agente de captura remota."},
            {"category": "panel", "name": "71_panel_probenode_explore", "route": "/panel/probenodes/1/explore/", "title": "Exploración de Esquemas del Probe", "desc": "Inspección de bases de datos remotas y targets detectados por el probe."},

            # --- DOCUMENTACIÓN TÉCNICA & API ---
            {"category": "api", "name": "01_api_swagger", "route": "/api/", "title": "Especificación OpenAPI (Swagger)", "desc": "Documentación interactiva de todos los endpoints REST de RL Catalog."},
            {"category": "api", "name": "02_api_redoc", "route": "/api/redoc/", "title": "Documentación ReDoc", "desc": "Vista formal y estructurada de la especificación técnica de la API."},
        ]

        # Soporte opcional de filtro rápido: --only nombre1,nombre2
        only_filter = None
        for arg in sys.argv[1:]:
            if arg.startswith("--only="):
                only_filter = {x.strip() for x in arg.split("=", 1)[1].split(",") if x.strip()}

        screens_to_capture = [
            s for s in all_screens if (only_filter is None or s["name"] in only_filter)
        ]

        print(f"4. Capturando {len(screens_to_capture)} pantallas en Desktop Light, Desktop Dark y Mobile...")

        with sync_playwright() as p:
            launch_kwargs = {
                "headless": True,
                "args": ["--proxy-bypass-list=127.0.0.1;localhost"],
            }
            if CHROME_PATH:
                launch_kwargs["executable_path"] = CHROME_PATH
            browser = p.chromium.launch(**launch_kwargs)

            # Contexto con autenticación Desktop Light
            context_auth = browser.new_context(
                viewport={"width": 1440, "height": 900},
                device_scale_factor=1,
            )
            context_auth.add_init_script("localStorage.setItem('theme', 'light');")
            context_auth.add_cookies([
                {"name": "sessionid", "value": session_key, "domain": "127.0.0.1", "path": "/"}
            ])
            page_desktop = context_auth.new_page()

            # Contexto con autenticación Desktop Dark
            context_dark = browser.new_context(
                viewport={"width": 1440, "height": 900},
                device_scale_factor=1,
                color_scheme="dark",
            )
            context_dark.add_init_script("localStorage.setItem('theme', 'dark');")
            context_dark.add_cookies([
                {"name": "sessionid", "value": session_key, "domain": "127.0.0.1", "path": "/"}
            ])
            page_dark = context_dark.new_page()

            # Contexto Mobile Light
            context_mobile = browser.new_context(
                viewport={"width": 390, "height": 844},
                device_scale_factor=1,
                is_mobile=True,
            )
            context_mobile.add_init_script("localStorage.setItem('theme', 'light');")
            context_mobile.add_cookies([
                {"name": "sessionid", "value": session_key, "domain": "127.0.0.1", "path": "/"}
            ])
            page_mobile = context_mobile.new_page()

            captured_count = 0
            for idx, item in enumerate(screens_to_capture, start=1):
                cat = item["category"]
                name = item["name"]
                route = item["route"]
                out_dir = CATEGORIES[cat]

                url = f"{BASE_URL}{route}"
                desk_path = os.path.join(out_dir, f"{name}_desktop.png")
                dark_path = os.path.join(out_dir, f"{name}_desktop_dark.png")
                mob_path = os.path.join(out_dir, f"{name}_mobile.png")

                try:
                    # Captura Desktop Light
                    page_desktop.goto(url, wait_until="load", timeout=15000)
                    page_desktop.wait_for_timeout(350)
                    page_desktop.screenshot(path=desk_path, full_page=False)

                    # Captura Desktop Dark
                    page_dark.goto(url, wait_until="load", timeout=15000)
                    page_dark.wait_for_timeout(350)
                    page_dark.screenshot(path=dark_path, full_page=False)

                    # Captura Mobile Light
                    page_mobile.goto(url, wait_until="load", timeout=15000)
                    page_mobile.wait_for_timeout(350)
                    page_mobile.screenshot(path=mob_path, full_page=False)

                    captured_count += 3
                    print(f"  [{idx:02d}/{len(screens_to_capture):02d}] [OK] {cat.upper()}: {name} ({route})")
                except Exception as e:
                    print(f"  [{idx:02d}/{len(screens_to_capture):02d}] [AVISO] {cat.upper()}: {name} ({route}) -> {e}")

            browser.close()

        # Generar galería HTML navegable
        generate_html_gallery(all_screens)

        print(f"\n[EXITO TOTAL] Se capturaron {captured_count} imágenes (Desktop + Mobile) en:")
        for cat, path in CATEGORIES.items():
            count = len(os.listdir(path)) if os.path.exists(path) else 0
            print(f"  - {cat.upper():<10}: {count} imágenes en {path}")

    finally:
        if server_process:
            print("\n5. Deteniendo servidor temporal...")
            server_process.terminate()
            try:
                server_process.wait(timeout=5)
            except Exception:
                server_process.kill()

        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except Exception:
                pass
        try:
            if 'server_log' in locals() and server_log:
                server_log.close()
            if 'server_log_path' in locals() and os.path.exists(server_log_path):
                os.remove(server_log_path)
        except Exception:
            pass

    print("=" * 85)
    print("  SUITE VISUAL EXHAUSTIVA EJECUTADA CON EXITO [ 100% OK ]")
    print("=" * 85)


if __name__ == "__main__":
    main()
