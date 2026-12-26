from .sql import SQLDataSourceHandler


class PostgreSQLDataSourceHandler(SQLDataSourceHandler):
    """
    Handler para PostgreSQL V1.
    Hereda la validación estructural de SQLDataSourceHandler.
    No realiza conexiones a BD (V2).
    """

    default_schema_name = "public"

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["postgresql"]
