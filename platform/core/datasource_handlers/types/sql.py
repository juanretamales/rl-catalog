from ..database import DatabaseDataSourceHandler


class SQLDataSourceHandler(DatabaseDataSourceHandler):
    """
    Handler base para bases de datos SQL V1.
    Valida la metadata estructuralmente (database_name, schema_default).
    """

    supports_schemas = True
    requires_schema_default = True

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["sql"]
