# RL Catalog — Sistema de Diseño Canónico (`rl-design-system`)

> **Fuente única de verdad visual para Site y Panel.**  
> Toda nueva pantalla, componente o refactor visual en `platform` debe ensamblarse con los tokens, clases, layouts y **Golden Blueprints** definidos en este documento. **No inventar paletas, variables ni estructuras paralelas.**

---

## 1. Filosofía Visual: "Una Sola Experiencia, Dos Propósitos"

Site (`portal/templates/`) y Panel (`panel/templates/`) comparten la **misma identidad visual y el mismo shell**, para que cambiar entre explorar y administrar sea natural y sin fricción:

| Aspecto | **Site** (`portal/base.html`) | **Panel** (`panel/base.html`) |
| :--- | :--- | :--- |
| **Propósito funcional** | Explorar, descubrir, leer, filtrar y entender el catálogo | Administrar, crear, editar, gobernar y auditar |
| **Topbar (`.topbar`)** | Logo `RL Catalog` + Buscador global (`.topbar-search`) + utilidades a la derecha (`ES`, notificaciones, tema, ayuda, avatar) | Logo `RL Catalog` + botón `.btn-soft` **`Volver al Portal`** + **idéntico bloque de utilidades** a la derecha |
| **Sidebar (`.app-sidebar`)** | Menú colapsable por dominios funcionales (`Inicio`, `Catálogo`, `Conocimiento`, `Organización`, `Acceso`, `Observabilidad`) | Misma arquitectura visual de grupos colapsables (`Dashboard`, `Catálogo`, `Conocimiento`, `Organización`, `Acceso`, `Observabilidad`, `Metadatos`) |
| **Interacción cruzada** | Nunca contiene botones CRUD directos; si un usuario autorizado necesita administrar/agregar, enlaza a Panel (`Gestionar en panel` / menú avatar) | Permite volver a Site (`Volver al Portal` o `Ver Site`) |
| **Desacoplamiento** | Puede desactivarse de forma independiente sin romper `panel` ni `api` | Puede desactivarse de forma independiente sin romper `site` ni `api` |

---

## 2. Stack Visual y Arquitectura CSS

Fuente de entrada única: [`core/templates/core/includes/base_head.html`](../../core/templates/core/includes/base_head.html) carga:
- **Bootstrap 5.3.3** (grilla, utilidades, modales, collapse, tablas, formularios).
- **Bootstrap Icons 1.11.3** (`bi bi-*`) y **Devicon** (iconos de motores de datos).
- **Hoja maestra:** [`portal/static/portal/css/theme.css`](../../portal/static/portal/css/theme.css), organizada en 3 capas modulares:
  - `base/`: `variables.css`, `reset.css`, `utilities.css`
  - `layout/`: `app.css`, `topbar.css`, `sidebar.css`, `footer.css`, `filter.css`
  - `components/`: `sidebar-type.css`, `buttons.css`, `forms.css`, `cards.css`, `badges.css`, `dropdowns.css`, `icons.css`
  - `pages/`: estilos específicos solo cuando una página compleja lo requiere (ej. `datasource-form.css`).

**Prohibido:** introducir Tailwind, librerías de componentes externas o frameworks CSS paralelos.

---

## 3. Archivo Único de Colores Institucionales (White-Label) y Modo Claro/Oscuro

Fuente única de verdad: [`portal/static/portal/css/base/variables.css`](../../portal/static/portal/css/base/variables.css).  
Por diseño, **ningún otro archivo CSS ni template puede contener colores literales (`#hex`, `rgb(...)` ni `rgba(...)`)**. De este modo, cualquier organización puede adaptar RL Catalog a sus colores institucionales editando **exclusivamente `base/variables.css`**.

El script [`portal/static/portal/js/theme.js`](../../portal/static/portal/js/theme.js) sincroniza **ambos atributos** en `<html>`: `data-theme` (tokens RL Catalog) y `data-bs-theme` (Bootstrap 5.3). Además, `variables.css` puentea automáticamente las variables de Bootstrap (`--bs-primary`, `--bs-primary-rgb`, `--bs-body-bg`, `--bs-body-color`, `--bs-border-color`, `--bs-link-color`, etc.) y `buttons.css` vincula `.btn-primary` / `.btn-outline-primary` a `--color-primary`, por lo que cambiar los colores institucionales en `variables.css` re-colorea tanto los componentes propios como Bootstrap en **Site, Panel y Accounts**.

| Token CSS | Light (`:root`) | Dark (`[data-theme="dark"]`) | Uso semántico |
| :--- | :--- | :--- | :--- |
| `--color-bg` | `#f4f7fb` | `#0f172a` | Lienzo de fondo de página |
| `--color-surface` | `#ffffff` | `#111827` | Cards, sidebar, topbar, inputs, dropdowns |
| `--color-surface-2` | `#eef3f8` | `#1f2937` | Superficies secundarias, hover suave, `.btn-soft`, `.badge-soft` |
| `--color-text` | `#1f2937` | `#e5eef8` | Texto principal y títulos |
| `--color-text-soft` | `#6b7280` | `#9ca3af` | Metadatos, subtítulos, placeholders, iconos secundarios |
| `--color-border` | `#d7e0ea` | `#334155` | Bordes de cards, inputs, sidebar y divisores |
| `--color-primary` / `--color-primary-rgb` | `#2c7be5` / `44, 123, 229` | `#60a5fa` / `96, 165, 250` | Color institucional primario (botones, grupo activo, enlaces, focus ring) |
| `--color-primary-hover` | `#1f6ad1` | `#3b82f6` | Hover de acciones primarias |
| `--color-on-primary` | `#ffffff` | `#ffffff` | Texto/iconos sobre fondo primario o semántico sólido |
| `--color-secondary` / `--color-secondary-rgb` | `#5c6f82` / `92, 111, 130` | `#94a3b8` / `148, 163, 184` | Estados neutros / secundarios |
| `--color-accent` / `--color-accent-rgb` | `#17a2b8` / `23, 162, 184` | `#22d3ee` / `34, 211, 238` | Acento institucional / degradado sutil del hero |
| `--color-success` / `--color-warning` / `--color-danger` | `#198754` / `#f59f00` / `#dc3545` | `#22c55e` / `#fbbf24` / `#f87171` | Estados semánticos (+ sus pares `*-rgb`) |
| `--color-focus-ring`, `--color-hero-*`, `--color-bg-glow-*` | Derivados de `*-rgb` | Derivados de `*-rgb` | Halos, degradados y foco calculados automáticamente desde la marca |
| `--shadow-soft`, `--shadow-card`, `--shadow-filter`, `--shadow-panel` | Sombras suaves claras | Sombras profundas oscuras | Elevación coherente en ambos modos |
| `--radius-lg` / `--radius-xl` / `--header-height` | `1rem` / `1.25rem` / `72px` | `1rem` / `1.25rem` / `72px` | Geometría consistente |

### Reglas estrictas de White-Label y Modo Claro/Oscuro
1. **Un único archivo de colores:** toda definición `#hex`, `rgb(...)` o `rgba(...)` vive exclusivamente en `portal/static/portal/css/base/variables.css` (validado automáticamente por `portal/tests/test_design_system_lint.py`).
2. **Paridad Claro y Oscuro obligatoria:** toda pantalla, tabla, card, badge, formulario, alerta y modal debe verse nítida y con contraste correcto tanto en modo claro (`data-theme="light"`) como oscuro (`data-theme="dark"`).
3. **Prohibido** usar clases que rompen modo oscuro (ej. `bg-white`, `bg-light`, `text-dark` sin variante adaptativa): usar `bg-body`, `bg-body-tertiary`, `text-body`, `text-body-secondary` o las variables `--color-*`.
4. **Prohibido** inventar prefijos como `--rl-*` que no existen en `variables.css`.

### Cómo personalizar RL Catalog con colores institucionales (Guía de 1 minuto)
Para aplicar los colores de una organización, solo editar en `base/variables.css`:
- En `:root`: `--color-primary`, `--color-primary-rgb`, `--color-primary-hover`, `--color-accent`, `--color-accent-rgb` (y opcionalmente `--color-on-primary` si el color de marca es claro).
- En `[data-theme="dark"], [data-bs-theme="dark"]`: sus equivalentes legibles sobre fondo oscuro.
No hace falta modificar ningún template ni ningún otro archivo CSS.

---

## 3.1 Matriz de Diseño Responsivo (Multi-Dispositivo)

Toda pantalla de Site y Panel debe ser plenamente usable en cualquier dispositivo, sin desbordamiento horizontal ni colapso de columnas:

| Viewport / Dispositivo | Rango de ancho | Reglas obligatorias de comportamiento |
| :--- | :--- | :--- |
| **Móvil** *(ej. `390x844`)* | `< 768px` | `.app-sidebar` oculto (`< 992px`), contenido principal `100%` ancho, cards apiladas en 1 columna (`col-12`), tablas siempre dentro de `.table-responsive`, filtros apilados verticalmente (`filter.css`), `.preview-panel` a ancho completo, formularios sin anchos fijos (`w-50` debe ser `w-100` con `max-width` o `col-12 col-md-6`), cero scroll horizontal. |
| **Tablet** | `768px – 991.98px` | Grillas de cards en 2 columnas (`col-md-6`), sidebar oculto/colapsado, acciones de cabecera con `flex-wrap`. |
| **Laptop / Desktop compacto** *(ej. `1024px–1440px`)* | `992px – 1439.98px` | `.app-sidebar` (`260px`) + columna principal fluida (`flex: 1 1 0%; min-width: 0;`) lado a lado — **nunca cae debajo del sidebar** (regla `.row:has(> .app-sidebar)` en `sidebar.css`). |
| **Desktop ancho** *(ej. `>= 1440px`)* | `>= 1440px` | Grillas de cards hasta 3 columnas (`col-xl-4`), `.page-shell` contenido en `max-width: 1700px`. |

> **Brecha responsiva detectada en auditoría (pendiente de mejora UI):** actualmente en `< 992px` `.app-sidebar` se oculta, pero `panel/includes/topnav.html` aún no expone un botón hamburguesa/Offcanvas para navegar el menú de Panel desde móvil/tablet (y en Site el buscador global `topbar-search` se oculta bajo `992px`). Al abordar pantallas móviles en V1, agregar navegación Offcanvas unificada en `topbar.html` y `topnav.html`.

---

## 4. Catálogo de Componentes Reutilizables

### Clases CSS RL Catalog disponibles
- **Botones (`components/buttons.css`):** `.btn-brand` (primario marca), `.btn-soft` (secundario suave de barra/topbar), `.btn-outline-soft`, `.icon-btn` (`40x40px` cuadrado redondeado), `.btn-link-soft`.
- **Cards (`components/cards.css`):** `.card-soft`, `.card-hover`, `.base-card` (con `.base-card-header`, `.base-card-title`, `.base-card-body`, `.base-card-context`, `.base-card-pill`, `.base-card-footer`), `.sidebar-card`, `.hero`, `.hero-kpi`.
- **Badges (`components/badges.css`):** `.badge` (pill `999px`), `.badge-soft`, `.badge-primary`, `.badge-success`, `.badge-warning`, `.badge-danger`, `.badge-outline-primary`, `.tag-link`.
- **Sidebar (`layout/sidebar.css`):** `.app-sidebar` (`260px` fijo en desktop `>=992px`), `.app-sidebar-sticky`, `.sidebar-menu`, `.sidebar-main-link`, `.sidebar-group`, `.sidebar-group-header`, `.sidebar-subitem`.
- **Formularios (`components/forms.css`):** `.form-control`, `.form-select`, `.form-label`, `.form-text`, `.search-input`.
- **Jerarquía de Organizaciones (`base/utilities.css`):** `.depth-0` a `.depth-4` (indentación progresiva obligatoria; no reemplazar por árboles JS ad-hoc).
- **Iconos (`components/icons.css`):** `.icon-box` (`2.75rem`).

### Includes Django oficiales (reutilizar antes de duplicar HTML)
- **Transversal (`core`):** `core/includes/base_head.html`
- **Site (`portal/includes/`):** `topbar.html`, `sidebar.html`, `footer.html`, `page_header_info.html`, `filters.html`, `h-filter.html`, `pagination.html`, `datasource_card.html`, `datadomain_card.html`, `organization_card.html`, `artifact_card.html`, `hero.html`.
- **Panel (`panel/includes/`):** `topnav.html`, `sidebar.html`, `footer.html`.

---

## 5. Los 4 Patrones de Layout Oficiales

1. **Simple Sidebar** *(ej. `inicio.html`, `datadomains.html`, todas las vistas de `panel/base.html`)*:
   - `.app-sidebar` (`260px`) a la izquierda + columna principal fluida (`flex: 1 1 0%; min-width: 0;`).
   - **Regla anti-quiebre responsivo:** en `sidebar.css`, `.row:has(> .app-sidebar)` fuerza `flex-wrap: nowrap` y `> div:last-child { flex: 1 1 0%; width: auto; min-width: 0; }` desde `992px`, evitando que el contenido caiga debajo del sidebar en pantallas de `1024px`–`1440px`.
2. **Double Sidebar** *(ej. `datasources.html`)*:
   - `.app-sidebar` (`260px`) + sidebar secundario de categorías (`aside.col-lg-2`) + columna de resultados fluida.
3. **Contextual Rail + Feed (Focus Discovery)** *(ej. `datadomain.html`, `organization.html`)*:
   - Breadcrumbs arriba + `aside.col-lg-3` (`.sidebar-card` de resumen + `filters.html`) + `div.col-lg-9` (lista de `.base-card` + `pagination.html`).
4. **Focus Mode con Tabs** *(ej. `datasource_detail.html`, `panel_datasource_detail.html`)*:
   - Encabezado de entidad + navegación por pestañas internas (Metadatos, Estructura, Relaciones, Gobernanza, Permisos, Adjuntos).

---

## 6. Los 4 Golden Blueprints HTML (Moldes Canónicos)

Al crear una pantalla nueva, **copiar el molde correspondiente y sustituir solo datos/rutas**.

### Blueprint 1A — Listado de Descubrimiento (Site)
```html
{% extends "portal/base.html" %}
{% block title %}Entidades | Data Portal{% endblock %}
{% block content %}
<section class="m-0 p-0">
    <div class="row g-4 m-0 p-0">
        {% include "portal/includes/sidebar.html" %}
        <div class="col-12 col-lg-10 p-3">
            {% include "portal/includes/page_header_info.html" with title="Título" info_id="entityInfo" description="Descripción breve." %}
            <div class="d-grid gap-3">
                {% for item in items %}
                    <article class="base-card bg-body border rounded shadow-sm p-4 d-flex flex-column gap-3">
                        <div class="base-card-header">
                            <h3 class="base-card-title fs-5 m-0">
                                <a href="..." class="text-decoration-none text-body fw-semibold">{{ item.name }}</a>
                            </h3>
                            <span class="badge text-bg-primary">{{ item.status }}</span>
                        </div>
                        <div class="base-card-body text-body-secondary">
                            <p class="m-0">{{ item.description|truncatewords:30 }}</p>
                        </div>
                    </article>
                {% empty %}
                    <div class="text-center py-5 bg-body-tertiary border rounded shadow-sm">
                        <i class="bi bi-search display-4 text-body-secondary mb-3 d-block"></i>
                        <h4 class="text-body-secondary">Sin resultados</h4>
                    </div>
                {% endfor %}
            </div>
            {% include "portal/includes/pagination.html" with page_obj=items pagination_label="Paginación" %}
        </div>
    </div>
</section>
{% endblock %}
```

### Blueprint 1B — Listado Administrativo (Panel)
```html
{% extends "panel/base.html" %}
{% block title %}Entidades | Panel{% endblock %}
{% block content %}
<div class="container-fluid py-3">
    <nav aria-label="breadcrumb" class="mb-3">
        <ol class="breadcrumb">
            <li class="breadcrumb-item"><a href="{% url 'panel_home' %}"><i class="bi bi-house"></i> Dashboard</a></li>
            <li class="breadcrumb-item active" aria-current="page">Entidades</li>
        </ol>
    </nav>

    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="mb-0"><i class="bi bi-collection text-primary me-2"></i>Entidades</h2>
        <a href="{% url 'panel_entity_create' %}" class="btn btn-brand shadow-sm">
            <i class="bi bi-plus-lg me-1"></i>Crear Entidad
        </a>
    </div>

    <div class="card shadow-sm mb-4">
        <div class="card-body">
            <form method="get" class="d-flex gap-2" style="max-width: 520px;">
                <input type="text" name="search" class="form-control" placeholder="Buscar..." value="{{ search }}">
                <button type="submit" class="btn btn-brand"><i class="bi bi-search"></i></button>
                {% if search %}<a href="?" class="btn btn-outline-soft"><i class="bi bi-x-lg"></i></a>{% endif %}
            </form>
        </div>
    </div>

    <div class="card shadow-sm">
        <div class="card-body p-0">
            <div class="table-responsive">
                <table class="table table-hover align-middle mb-0">
                    <thead>
                        <tr>
                            <th>Código</th>
                            <th>Nombre</th>
                            <th>Estado</th>
                            <th class="text-end">Acciones</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td><code>{{ item.code }}</code></td>
                            <td>{{ item.name }}</td>
                            <td><span class="badge badge-soft">{{ item.status }}</span></td>
                            <td class="text-end">
                                <a href="..." class="btn btn-sm btn-primary"><i class="bi bi-pencil"></i> Editar</a>
                            </td>
                        </tr>
                        {% empty %}
                        <tr>
                            <td colspan="4" class="text-center py-5 text-body-secondary">
                                <i class="bi bi-inbox fs-1 d-block mb-2"></i>No se encontraron registros.
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### Blueprint 2 — Detalle Contextual / Focus Mode (Site)
Referencia dorada: [`portal/templates/portal/site/knowledge/datadomain.html`](../../portal/templates/portal/site/knowledge/datadomain.html) (breadcrumbs + `aside.col-lg-3` con `.sidebar-card` y `filters.html` + `div.col-lg-9` con `.base-card` y `pagination.html`).

### Blueprint 3 — Formulario CRUD (Panel)
```html
{% extends "panel/base.html" %}
{% block title %}{% if object %}Editar{% else %}Crear{% endif %} Entidad | Panel{% endblock %}
{% block content %}
<div class="container-fluid py-3">
    <div class="mb-3">
        <a href="{% url 'panel_entities' %}" class="btn btn-outline-soft btn-sm">
            <i class="bi bi-arrow-left me-1"></i>Volver al listado
        </a>
    </div>
    <div class="card shadow-sm" style="max-width: 820px;">
        <div class="card-header">
            <h4 class="mb-0">{% if object %}Editar{% else %}Nueva{% endif %} Entidad</h4>
        </div>
        <div class="card-body">
            <form method="post" novalidate>
                {% csrf_token %}
                {{ form.as_p }}
                <div class="d-flex justify-content-end gap-2 pt-3 border-top">
                    <a href="{% url 'panel_entities' %}" class="btn btn-soft">Cancelar</a>
                    <button type="submit" class="btn btn-brand">
                        <i class="bi bi-check-lg me-1"></i>Guardar
                    </button>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
```

### Blueprint 4 — Confirmación Destructiva (Panel)
Referencia dorada: [`panel/templates/panel/knowledge/datadomain_confirm_delete.html`](../../panel/templates/panel/knowledge/datadomain_confirm_delete.html) (card centrada `col-md-6 offset-md-3`, header `bg-danger text-white`, advertencia explícita de acción irreversible, botón `btn-danger` + `Cancelar` `btn-soft`/`btn-secondary`).

### Blueprint 5 — Autenticación y Perfil (`accounts/`)
- **Vistas de autenticación (`login`, `password_reset*`):** Nunca deben renderizar HTML crudo sin diseño. Extienden una base limpia con `core/includes/base_head.html`, `theme.js`, atributos `data-theme`/`data-bs-theme` en `<html>` y una `.card-soft` centrada (`max-width: 420px`) usando `.form-label`, `.form-control` y `.btn-brand`.
- **Perfil y cambio de contraseña (`perfil.html`, `profile_edit.html`, `password_change*.html`):** Usan el patrón *Simple Sidebar* (`portal/includes/sidebar.html` + `col-12 col-lg-10`) con `.card-soft`, etiquetas en sentence case (`.form-label`, sin abuso de `text-uppercase`) y badges semánticos de `badges.css`.

### Blueprint 6 — Vistas de Grafos, Linaje y Mapa Estelar (VueFlow)
- Aplica a `star_map.html`, `lineage_global.html`, `panel_lineage_global.html` y pestañas de diagramas en `datasource_detail.html`.
- Los estilos de canvas/nodos deben vivir en `portal/static/portal/css/pages/` (evitar bloques `<style>` masivos inline).
- Todos los nodos, bordes, grillas de fondo (`Background`) y modales de detalle deben usar exclusivamente tokens `--color-*` / `--bs-*` (cero `pattern-color="#aaa"`, cero `bg-light` o `text-dark`).

### Blueprint 7 — Páginas de Estado (`404.html`, `acceso_denegado.html`) y ServiceDesk
- `404.html` y `acceso_denegado.html` cargan `core/includes/base_head.html` y `theme.js`, usando `.card-soft` y tokens `--color-*` (prohibido `#hex`/`rgba` inline).
- `servicedesk/` sigue Bootstrap 5.3 puro (`fw-bold`, `text-body-secondary`, `.card-soft`, `bg-body-tertiary`) sin clases heredadas de Bootstrap 4 (`font-weight-bold`).

---

## 7. Checklist de Aprobación Visual y Accesibilidad (Obligatorio antes de entregar pantalla)

- [ ] Extiende de `portal/base.html` (Site), `panel/base.html` (Panel) o una base Auth/Estado con `core/includes/base_head.html` y `theme.js`.
- [ ] **Archivo único de colores:** cero `#hex`, `rgb(...)` ni `rgba(...)` fuera de `portal/static/portal/css/base/variables.css`.
- [ ] **Paridad Light & Dark:** verificado visualmente en `data-theme="light"` y `data-theme="dark"` sin clases que rompan contraste (`bg-white`, `bg-light`, `text-dark`).
- [ ] **Accesibilidad (A11y Floor):**
  - Todo input de búsqueda o filtro tiene `<label for="...">` (visible o `.visually-hidden`) o `aria-label`.
  - Botones de solo icono incluyen `aria-label`; el selector de tema actualiza `aria-pressed`.
  - Cero `href="javascript:void(0)"` o elementos `<div>`/`<li>` clicables sin `<button>`/`<a href>` o soporte de teclado (`tabindex="0"` + Enter/Space).
  - Indicador `:focus-visible` visible con `--color-primary` y soporte `@media (prefers-reduced-motion: reduce)`.
- [ ] **Responsivo multi-dispositivo:** probado en Mobile (`390x844`, tablas con `.table-responsive`, sin overflow horizontal), Tablet (`768px`), Laptop (`992px–1440px`, sidebar + contenido lado a lado) y Desktop (`1440x900`).
- [ ] Respeta separación Site (lectura) vs. Panel (administración).
- [ ] Pasa el lint automático (`portal/tests/test_design_system_lint.py`) y el flujo `rl-screen-qa`.
