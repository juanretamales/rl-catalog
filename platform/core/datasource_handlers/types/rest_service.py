from ..base import BaseDataSourceHandler

class RestServiceDataSourceHandler(BaseDataSourceHandler):
    """
    Handler para Servicio REST (API Externa) V1.
    Valida la metadata estructuralmente.
    No realiza peticiones HTTP (V2).
    """

    @classmethod
    def get_type_codes(cls) -> list[str]:
        return ["rest_service", "rest_api", "api_rest"]

    def get_metadata_schema(self) -> dict:
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "metadata_version": {"type": "integer"},
                "auth_strategy": {"type": "string"},
                "openapi_spec_version": {"type": "string"}
            },
            "required": ["metadata_version", "auth_strategy"],
            "additionalProperties": False
        }

    def get_default_metadata(self) -> dict:
        return {
            "metadata_version": 1,
            "auth_strategy": "None",
            "openapi_spec_version": ""
        }
