"""Contract regression tests for the OpenAPI schema (drf-spectacular)."""

import pytest
from django.urls import reverse
from drf_spectacular.drainage import GENERATOR_STATS
from drf_spectacular.generators import SchemaGenerator
from drf_spectacular.validation import validate_schema


@pytest.mark.django_db
class TestOpenAPISchemaContract:
    def test_openapi_schema_generates_without_errors_or_warnings(self):
        GENERATOR_STATS.reset()
        generator = SchemaGenerator()
        schema = generator.get_schema(request=None, public=True)

        assert schema is not None
        assert "openapi" in schema
        assert "paths" in schema
        validate_schema(schema)

        assert not GENERATOR_STATS._error_cache, (
            f"OpenAPI schema errors: {list(GENERATOR_STATS._error_cache)}"
        )
        assert not GENERATOR_STATS._warn_cache, (
            f"OpenAPI schema warnings: {list(GENERATOR_STATS._warn_cache)}"
        )

    def test_openapi_schema_contains_core_v1_endpoints(self):
        generator = SchemaGenerator()
        schema = generator.get_schema(request=None, public=True)
        paths = schema["paths"]

        expected_prefixes = [
            "/api/datasources/",
            "/api/search/",
            "/api/organizations/",
            "/api/datadomains/",
            "/api/glossaries/",
            "/api/rlprobenodes/",
            "/api/datasourceattachments/",
            "/api/accessrequests/",
        ]
        for prefix in expected_prefixes:
            assert any(p.startswith(prefix) for p in paths), (
                f"Expected OpenAPI path starting with '{prefix}' not found in schema."
            )

    def test_schema_endpoint_returns_200(self, client):
        resp = client.get(reverse("schema"))
        assert resp.status_code == 200
        assert b"openapi" in resp.content
