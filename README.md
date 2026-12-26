<div align="center">

# ✦ RL Catalog — Open Data & AI Governance Platform

**Catálogo institucional de datos e inteligencia artificial, linaje interactivo, control de acceso y recolección Read-Only Zero-Trust.**

[![Version](https://img.shields.io/badge/version-v0.2.x%20Beta-2c7be5?style=for-the-badge)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-AGPL--3.0-198754?style=for-the-badge)](LICENSE.md)
[![Python](https://img.shields.io/badge/Python-3.12%2B%20%7C%20Django%206-3776AB?style=for-the-badge&logo=django&logoColor=white)](platform/README.md)
[![Go](https://img.shields.io/badge/Go-1.26%20%7C%20rl--probe-00ADD8?style=for-the-badge&logo=go&logoColor=white)](platform/docs/roadmap.md)
[![Security](https://img.shields.io/badge/Security-OWASP%20ZAP%20%2B%20HMAC%20%2F%20Ed25519-dc3545?style=for-the-badge)](platform/docs/audits/security/release_v1.0_strix_audit.md)

[Características](#-características-principales) · [Capturas](#-recorrido-visual) · [Arquitectura](#-arquitectura-del-ecosistema) · [Inicio Rápido](#-inicio-rápido) · [Versiones y Roadmap](#-versiones-y-roadmap) · [Licencia](#-licencia)

</div>

---

## 💡 ¿Qué es RL Catalog?

**RL Catalog** centraliza el descubrimiento, documentación, clasificación, linaje, calidad y gobernanza de activos de datos e IA sin acoplar credenciales ni acceso directo a bases de datos productivas desde la capa web.

El ecosistema separa estrictamente el **plano de control** (**`platform`**) del **agente de introspección Read-Only** (**`rl-probe`**, en Go):

```mermaid
flowchart LR
    subgraph RedInterna["Red Interna / VPC / On-Premise"]
        DB[("PostgreSQL · Oracle · MySQL<br/>SQL Server · MongoDB · OpenAPI<br/>MLflow · Ollama · MCP")]
        Probe["rl-probe (Go)<br/>• 100% Read-Only<br/>• Política local prevalente<br/>• Auditoría inmutable + S3/SIEM/Syslog"]
        DB -->|"Consultas de catálogo"| Probe
    end

    subgraph PlanoControl["Plano de Control Central"]
        Platform["platform (Django 6 + DRF)<br/>• Site (Descubrimiento) & Panel (Gobernanza)<br/>• Schema Versioning & Time Machine<br/>• Data Quality & Observabilidad"]
    end

    Probe <-->|"JSON Canónico<br/>Ed25519 / HMAC-SHA256"| Platform
```

> **Principio Zero-Data / Zero-Trust:** por contrato, `rl-probe` **nunca ejecuta `SELECT` sobre filas de negocio**. Se limita estrictamente a metadatos estructurales, linaje y métricas seguras, separando el plano de gobernanza/catálogo de cualquier futuro *gateway* de consultas analíticas (`rl-gateway`).

---

## 📸 Recorrido Visual

> **Paridad total Light & Dark** construida sobre tokens CSS únicos (`variables.css`) y Bootstrap 5.3.

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Portal de Descubrimiento (Light)</strong><br/><br/>
      <img src="platform/docs/visual_snapshots/site/01_site_inicio_desktop.png" alt="RL Catalog Site Home Light" />
    </td>
    <td align="center" width="50%">
      <strong>Portal de Descubrimiento (Dark)</strong><br/><br/>
      <img src="platform/docs/visual_snapshots/site/01_site_inicio_desktop_dark.png" alt="RL Catalog Site Home Dark" />
    </td>
  </tr>
  <tr>
    <td align="center">
      <strong>Explorador con Árbol de Tipos</strong><br/><br/>
      <img src="platform/docs/visual_snapshots/site/02_site_catalogo_explorador_desktop.png" alt="Explorador de Catálogo" />
    </td>
    <td align="center">
      <strong>Ficha Técnica, Estructura y Gobernanza</strong><br/><br/>
      <img src="platform/docs/visual_snapshots/site/03_site_ficha_datasource_desktop.png" alt="Ficha DataSource" />
    </td>
  </tr>
  <tr>
    <td align="center">
      <strong>Mapa de Linaje Global Interactivo</strong><br/><br/>
      <img src="platform/docs/visual_snapshots/site/06_site_linaje_global_desktop.png" alt="Linaje Global" />
    </td>
    <td align="center">
      <strong>Panel de Administración y Gobernanza</strong><br/><br/>
      <img src="platform/docs/visual_snapshots/panel/03_panel_datasources_admin_desktop.png" alt="Panel Admin DataSources" />
    </td>
  </tr>
</table>

---

## ✨ Características Principales

* **Catálogo Unificado de Datos e IA:** `DataSource` (tablas, vistas, APIs, modelos IA, *vector stores*, volúmenes y servidores MCP), `Artifact` (`ML_TRAINING`, `RAG_PIPELINE`, `AI_AGENT`, `INFERENCE`), glosarios de negocio, dominios, organizaciones jerárquicas y **Model Cards**.
* **Gobernanza y Control de Acceso Granular:** Niveles de visibilidad (`PUB`, `INT`, `IOR`, `RSI`, `RES`), comités DAMA (`GovernanceGroup`), roles de responsabilidad (`Data Owner`, `Data Steward`, `Human Oversight EU AI Act`), concesión/expiración automática de permisos y *ServiceDesk* opcional para solicitudes de acceso.
* **Schema Versioning & Time Machine:** Reconciliación SemVer (`MAJOR`/`MINOR`/`PATCH`) sin borrado destructivo (`MISSING_IN_SOURCE`), centro de resolución 3-way merge (`/panel/conflicts/`), historial de snapshots con deltas de volumetría (`/panel/structures/<id>/history/`) y archivo de tablas eliminadas.
* **Observabilidad y Data Quality:** Monitoreo de *uptime*, latencia, frescura (`/panel/observability/`) y métricas de calidad (`null_rate`, duplicados, `quality_score` en `/panel/quality/`).
* **Agente Edge Zero-Trust (`rl-probe`):** Binario Go autocontenido, estrictamente *Read-Only*, enrollment con token efímero + rotación **Ed25519**, exportación de auditoría a **S3 / SIEM / Syslog** y conectores certificados para `postgresql` (+ `pgvector`), `mysql`, `oracle`, `sqlserver`, `mongodb`, `openapi`, `mlflow`, `ollama`/`openai_compat` y `mcp`.
* **API OpenAPI 3.0 Documentada:** Contrato validado automáticamente (`0` errores/warnings) en [openapi.yaml](platform/docs/openapi.yaml).

---

## 🚀 Inicio Rápido

### 1. Requisitos
* **Python 3.12+** (recomendado `3.14` con `.venv`) y **PostgreSQL 15+** (o SQLite para pruebas locales)
* **Go 1.24+** (solo si compilas/ejecutas el repositorio hermano `rl-probe`)
* **Docker Desktop** (opcional, para stack efímero y escaneo OWASP ZAP)

### 2. Levantar `platform` en desarrollo
```powershell
cd platform
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Aplicar migraciones y semillas de IA / gobernanza
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_ai_governance
.\.venv\Scripts\python.exe manage.py createsuperuser

# Iniciar servidor local
.\.venv\Scripts\python.exe manage.py runserver
```
Accede a:
* **Site (Catálogo):** `http://127.0.0.1:8000/`
* **Panel (Administración):** `http://127.0.0.1:8000/panel/`
* **Swagger / OpenAPI:** `http://127.0.0.1:8000/api/`

### 3. Vincular un agente `rl-probe` (1 comando)
En `/panel/probenodes/` genera un token efímero de un solo uso y ejecútalo en el servidor del Probe:
```bash
rl-probe enroll --rl-url http://127.0.0.1:8000 --token rlp_enroll_xxxxxxxx --config config.yaml
rl-probe serve --config config.yaml
```

### 4. Pruebas y Auditoría de Seguridad Local
```powershell
# Suite completa de platform (SQLite :memory:, 330+ tests)
cd platform
.\.venv\Scripts\python.exe scripts\run_all_tests.py

# Suite de rl-probe (en el repositorio hermano rl-probe)
cd ../rl-probe
go vet ./...
go test -count=1 ./...

# Escaneo dinámico OWASP ZAP (Web + OpenAPI) en Docker efímero sin LLM (desde la raíz del proyecto)
docker compose -f docker-compose.strix.yml --env-file .env.strix up -d --wait
docker compose -f docker-compose.strix.yml --env-file .env.strix --profile zap run --rm zap
docker compose -f docker-compose.strix.yml down -v --remove-orphans
```

---

## 📦 Versiones y Roadmap

| Versión | Estado | Alcance Principal | Referencia |
| :--- | :--- | :--- | :--- |
| **`v0.2.x` (Beta)** | 🚧 Activo | Todo el ciclo previo a V1: núcleo Site/Panel, Gobernanza, Linaje, `rl-probe`, conectores, Schema Versioning, Calidad, Observabilidad y futura SPA `rl-web`. Cada hito importante en `master` avanza el tag `0.2.X`. | [roadmap.md](platform/docs/roadmap.md) |
| **`v1.0.0` (GA)** | 🎯 Objetivo Final de Beta | Se lanzará únicamente al completar el roadmap completo, la expansión de conectores y la comparativa final de robustez frente a otros catálogos (Site, Panel, `rl-probe`, `rl-web`). | [roadmap.md](platform/docs/roadmap.md) |

---

## 📁 Estructura del Proyecto

```text
rl/
├── platform/             # Plano de control Django 6 + DRF + UI nativa
│   ├── accounts/                # Identidad, login unificado, perfil y recuperación
│   ├── api/                     # Endpoints REST + contrato OpenAPI
│   ├── core/                    # Modelos, handlers, servicios de dominio, plugins
│   ├── panel/                   # Administración, conflictos, calidad, observabilidad
│   ├── portal/                  # Site público/autenticado, CSS tokens y Design System
│   ├── servicedesk/             # Solicitudes de acceso (opcional por feature flag)
│   └── docs/                    # Documentación viva, roadmap, diseño y snapshots
├── docker-compose.strix.yml     # Stack efímero para OWASP ZAP / Strix
├── CHANGELOG.md                 # Historial de versiones
└── LICENSE.md                   # Licencia GNU AGPL-3.0
```

---

## 📄 Licencia

Distribuido bajo la licencia **GNU Affero General Public License v3.0 (AGPL-3.0)**. Consulta [LICENSE.md](LICENSE.md) para más detalles.

> **Copyright © 2026 Juan Retamales** — Construido con foco en soberanía de datos, trazabilidad y gobernanza práctica.
