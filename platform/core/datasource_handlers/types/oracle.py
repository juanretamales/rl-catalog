from .sql import SQLDataSourceHandler

class OracleDataSourceHandler(SQLDataSourceHandler):
    """
    Handler para Oracle V1.
    Hereda la validación estructural de SQLDataSourceHandler.
    No realiza conexiones a BD (V2).
    """

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["oracle"]
