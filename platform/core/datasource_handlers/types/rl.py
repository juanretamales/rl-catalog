from ..base import BaseDataSourceHandler

class RLDataSourceHandler(BaseDataSourceHandler):
    """
    Handler para el propio catálogo RL Catalog V1.
    Utilizado cuando un DataSource representa a otro sistema RL Catalog, 
    o partes internas del sistema.
    """

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["rl"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "instance_url": {
                    "type": "string",
                    "pattern": "^https?://"
                }
            },
            "required": ["metadata_version", "instance_url"],
            "additionalProperties": False
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "instance_url": ""
        }
