# Documentación de RL Catalog

Bienvenido a la documentación oficial de **RL Catalog** (anteriormente *RL Catalog*). Este directorio contiene la identidad de marca, las reglas arquitectónicas, los modelos de dominio, el roadmap y el estado actual del proyecto.

## Orden de Lectura Recomendado (Especialmente para IA)

Para entender el estado actual y las reglas que rigen el proyecto, se debe seguir el siguiente orden estricto de lectura:

0. **[brand_identity.md](brand_identity.md)**: Identidad comercial, isotipo oficial, simbología y diferenciación frente a la nomenclatura técnica.
1. **[assistant_context.md](assistant_context.md)**: Reglas duras y restricciones arquitectónicas que no deben romperse.
2. **[architecture_status.md](architecture_status.md)**: Estado real de avance de cada módulo.
3. **[architecture.md](architecture.md)**: Conceptos fundacionales y diseño a alto nivel de RL Catalog.
4. **[domain_model.md](domain_model.md)**: Modelos de base de datos, relaciones y reglas de negocio.
5. **[project_map.md](project_map.md)**: Estructura de directorios y ubicación de componentes clave.
6. **[conventions.md](conventions.md)**: Convenciones de código, nombrado y estilo.
7. **[roadmap.md](roadmap.md)**: Hitos futuros y estado del desarrollo a largo plazo.

## Diseño Técnico (Vigente)
Las decisiones técnicas aprobadas sobre módulos específicos se encuentran en `design/`:
- [design/datasource_handlers_model.md](design/datasource_handlers_model.md)
- [design/infrastructure_model.md](design/infrastructure_model.md)
- [design/technical_asset_model.md](design/technical_asset_model.md)

## Auditorías y Deuda Técnica (Histórico)
Las revisiones, migraciones de UI y auditorías pasadas se encuentran archivadas en `audits/` divididas por categoría (`backend/` y `ui_templates/`) para mantener la raíz limpia y no confundir el estado vigente con problemas ya resueltos o pospuestos.
- [audits/](audits/)
