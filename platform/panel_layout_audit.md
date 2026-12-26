# RL Catalog Panel UX Audit — Layout y Navegación

## 1. Layout inconsistente

* `base.html` define contenedor base: `<div class="container-fluid mt-4">` → `row` → `col-md-10`.
* `datasource_list.html`: Usa `{% block breadcrumbs %}` y estructura estándar de tabla en `<div class="card shadow-sm">`. Correcto.
* `panel_datasource_detail.html`: Omite `{% block breadcrumbs %}`. Usa breadcrumbs manuales o los ignora.
* `datasource_form.html`: Duplica contenedor. Define `<div class="container-fluid mt-4 mb-5">` dentro del `{% block content %}`, causando doble padding/margin.
* `datasource_form.html`: No usa `{% block breadcrumbs %}`. Usa `<div class="page-shell">` y estructura propia, rompiendo jerarquía visual del panel.

---

## 2. Sidebar

* **Selección activa incorrecta**: `sidebar.html` marca activo si `url_name == 'panel_datasources'`. Vistas como `panel_datasource_detail` o `panel_datasource_edit` no coinciden. Ítem de menú pierde foco activo.
* **Grupo colapsado**: Sidebar expande "Catálogo" si `url_name in 'panel_datasources ...'`. Faltan rutas `panel_datasource_detail` y `panel_datasource_edit`. Grupo se cierra al editar.
* **Menús abiertos simultáneamente**: Bloques `.collapse` no usan atributo `data-bs-parent`. Bootstrap no cierra menús previos al abrir nuevos.
* **Jerarquía**: Código hardcoded masivo en `if` de template en lugar de variable de contexto o tag personalizado (ej. `startswith`).

---

## 3. Topbar

* **Franja visual**: `base.html` aplica `.mt-4` al `container-fluid` principal (línea 10). Genera margen superior visible bajo la `topbar`.
* **Diferencias Site/Panel**: En Site, contenido usualmente pega al nav o maneja su propio padding. Panel fuerza `mt-4` global, rompiendo componentes que necesitan ir pegados arriba.

---

## 4. Componentes reutilizables

* **Cards**: Repetición manual de `<div class="card shadow-sm mb-4"><div class="card-header bg-body-tertiary fw-bold">` en múltiples templates (`list`, `detail`, `form`). Podría ser include o macro.
* **Breadcrumbs**: Implementación dispersa. Unos usan bloque, otros meten HTML manual, otros `btn-outline-secondary` para volver (`datasource_form.html`).
* **Botones Site/Panel**: Lógica de "Ver Site" repetida en header de `list`, `detail`, `form`.

---

## 5. Plan de corrección

**Fase 1: Layout base**
1. Remover `.mt-4` de `base.html` (`container-fluid`).
2. Mover control de margin top a nivel de contenido o `page-header`.
3. Estandarizar `{% block breadcrumbs %}` en todas las vistas Panel.

**Fase 2: Sidebar**
1. Agregar `id="sidebarAccordion"` al contenedor principal del nav.
2. Agregar `data-bs-parent="#sidebarAccordion"` a cada `.collapse` para auto-cerrar.
3. Cambiar validación de string exacto por verificación de prefijo (ej. `if 'panel_datasource' in url_name`) para mantener grupo abierto e ítem activo en CRUD.

**Fase 3: Topbar**
1. Unificar margen inferior de `topbar.html` (o `topnav.html`) para que empuje contenido de forma consistente con Site.
2. Aislar contenedor principal para evitar scroll horizontal si hay gutters.

**Fase 4: Pantallas específicas**
1. `datasource_form.html`: Remover `container-fluid` interno. Reemplazar botones back por breadcrumbs. Ajustar `.page-shell` a card estándar de Panel.
2. `panel_datasource_detail.html`: Implementar `{% block breadcrumbs %}`. Estandarizar headers de card.
