-- =============================================================================
-- Fase 6.5: Índices recomendados para PostgreSQL (RL Catalog Platform)
-- =============================================================================
-- Diseñados a partir de EXPLAIN (ANALYZE, BUFFERS) sobre 250,000+ campos.
-- En producción usar CONCURRENTLY fuera de bloque transaccional para cero locks.

-- 1. Joins y paginación determinista Structure -> Field y DataSource -> Structure
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_field_structure_id_id
    ON core_datasourcefield (structure_id, id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_structure_ds_id_id
    ON core_datasourcestructure (datasource_id, id);

-- 2. Filtros de visibilidad (Exists en filter_visible_datasources)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_status_id
    ON core_datasource (status, id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_vis_status
    ON core_datasource (visibility_level_id, status);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_org_org_ds
    ON core_datasourceorganization (organization_id, datasource_id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_perm_active_user
    ON core_datasourcepermissiongrant (datasource_id, subject_user_id, valid_from, valid_until)
    WHERE status = 'ACTIVE';

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_perm_active_group
    ON core_datasourcepermissiongrant (datasource_id, subject_group_id, valid_from, valid_until)
    WHERE status = 'ACTIVE';

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_resp_active_user
    ON core_datasourceresponsibilityassignment (datasource_id, user_id, valid_from, valid_until)
    WHERE revoked_at IS NULL;

-- 3. Búsqueda global (icontains) con pg_trgm (si la extensión está habilitada)
-- CREATE EXTENSION IF NOT EXISTS pg_trgm;
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_name_trgm ON core_datasource USING gin (name gin_trgm_ops);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_code_trgm ON core_datasource USING gin (code gin_trgm_ops);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ds_desc_trgm ON core_datasource USING gin (description gin_trgm_ops);
