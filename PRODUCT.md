# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Primary users:** Internal analysts, data engineers, and business teams using **Site** to discover, understand, and request access to data and AI assets.
- **Secondary users:** Data stewards, owners, and platform administrators using **Panel** for catalog CRUD, structure metadata curation, governance roles, permissions, and probe management.

## Product Purpose
RL Catalog (formerly RL Catalog) is an institutional data and AI governance catalog that unifies asset discovery, structure/lineage exploration, access control, and metadata harvesting without requiring direct database access from the catalog UI.

## Positioning
- Strict functional separation between read-only discovery (**Site**) and administrative operations (**Panel**) sharing one unified visual language.
- Read-only, HMAC-SHA256 authenticated metadata harvesting via the independent **RL Probe** Go service across multiple SQL, NoSQL, and OpenAPI sources.
- Single-source-of-truth institutional theming so any organization can adopt its own brand palette in both light and dark modes.

## Operating Context
- **platform:** Django 6 + DRF + native Django templates (`portal`, `panel`, `accounts`, `servicedesk`) backed by PostgreSQL (`rl_catalog_db`).
- **rl-probe:** Independent Go service (`../rl-probe`, sibling repository) communicating over `/v1/*` with HMAC-SHA256.
- **Visual design system:** Bootstrap 5.3 + modular CSS (`platform/portal/static/portal/css/`), tested via `portal/tests/test_design_system_lint.py` and visual snapshots.

## Capabilities and Constraints
- **Capabilities:** Catalog exploration, structure/field metadata editing, interactive ER/API diagrams, Global Lineage & Mapa Estelar (`VueFlow`), visibility levels (`IOR`, `RSI`, `RES`), access requests (`servicedesk`), and OpenAPI schema export.
- **Constraints:** Light and Dark mode (`[data-theme="dark"]` + `[data-bs-theme="dark"]`) parity is mandatory on every screen; all color literals must live exclusively in `platform/portal/static/portal/css/base/variables.css`; responsive desktop, tablet, and mobile layouts are required.

## Brand Commitments
- **Name:** RL Catalog.
- **Theming:** Single-file institutional color variables (`variables.css`) supporting white-label organizational palettes across Light and Dark modes.

## Evidence on Hand
- Canonical design system reference: `platform/docs/design/design_system.md`
- Visual snapshots baseline: `platform/docs/visual_snapshots/`
- Architecture & roadmap: `platform/docs/architecture.md`, `platform/docs/roadmap.md`

## Product Principles
1. Explore in **Site**, administer in **Panel** — same experience, distinct intent.
2. One source of truth for institutional colors (`variables.css`) with full Light/Dark parity.
3. Read-only, least-privilege metadata harvesting via **RL Probe**.
4. Responsive, accessible, uncluttered layouts across desktop and mobile.
