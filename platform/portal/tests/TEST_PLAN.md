# Plan de pruebas del portal

Este directorio organiza las pruebas por capa y dominio para evitar un refactor
grande cuando el proyecto crezca.

## Orden de ejecucion conceptual

1. `panel_access`
   - Proteccion del panel.
   - Acceso anonimo.
   - Acceso usuario normal.
   - Acceso staff/admin.

2. `panel_organization`
   - CRUD administrativo de `Organization`.
   - Campos de ciclo de vida.
   - Soft delete para staff.
   - Hard delete solo admin/superuser.

3. `panel_datadomain`
   - CRUD administrativo de `DataDomain`.
   - Campos de ciclo de vida.
   - Soft delete para staff.
   - Hard delete solo admin/superuser.

4. `site_organization`
   - Listado publico de organizaciones.
   - Detalle publico.
   - Ocultamiento de privadas/inactivas/eliminadas para anonimos.
   - Visibilidad ampliada para staff sin mostrar eliminadas.

5. `site_datadomain`
   - Listado publico de dominios.
   - Detalle publico.
   - Ocultamiento de privados/inactivos/eliminados para anonimos.
   - Visibilidad ampliada para staff sin mostrar eliminados.

6. `site_datasource` (pendiente)
   - Listado publico de DataSource.
   - Detalle.
   - Drafts propios.
   - Borradores visibles solo a usuarios con permisos.
   - Eliminados fuera del site.

7. `api_*` (pendiente)
   - Equivalencia funcional con `site`/`panel` cuando aplique.
   - Contratos REST.
   - Reglas compartidas desde `core`.

## Regla de archivo

Cada archivo de prueba debe seguir el patron:

`test_<capa>_<dominio>.py`

Ejemplos:

- `test_panel_organization.py`
- `test_panel_datadomain.py`
- `test_site_organization.py`
- `test_site_datadomain.py`
- `test_site_datasource.py`

## Regla funcional de delete

- Staff/moderador: eliminar desde UI debe ser soft delete (`status=DELETED`).
- Admin/superuser: puede hacer delete fisico desde panel o API.
- Otros flujos: no deben eliminar fisicamente registros con trazabilidad.
