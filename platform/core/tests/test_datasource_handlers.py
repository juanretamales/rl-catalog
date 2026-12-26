import unittest
from core.datasource_handlers import (
    BaseDataSourceHandler,
    DatabaseDataSourceHandler,
    DataSourceHandlerRegistry,
    MetadataValidationError,
    HandlerNotRegisteredError,
    GenericDataSourceHandler
)
from core.datasource_handlers.types.sql import SQLDataSourceHandler
from core.datasource_handlers.types.postgresql import PostgreSQLDataSourceHandler
from core.datasource_handlers.types.oracle import OracleDataSourceHandler
from core.datasource_handlers.types.rl import RLDataSourceHandler


class TestDataSourceHandlerRegistry(unittest.TestCase):
    def test_registry_resolves_correct_handlers(self):
        self.assertIsInstance(DataSourceHandlerRegistry.get_handler("postgresql"), PostgreSQLDataSourceHandler)
        self.assertIsInstance(DataSourceHandlerRegistry.get_handler("oracle"), OracleDataSourceHandler)
        self.assertIsInstance(DataSourceHandlerRegistry.get_handler("sql"), SQLDataSourceHandler)
        self.assertIsInstance(DataSourceHandlerRegistry.get_handler("rl"), RLDataSourceHandler)
        self.assertIsInstance(DataSourceHandlerRegistry.get_handler("unknown"), GenericDataSourceHandler)


class TestSQLDataSourceHandler(unittest.TestCase):
    def setUp(self):
        self.handler = SQLDataSourceHandler()

    def test_valid_metadata(self):
        metadata = {
            "metadata_version": 1,
            "database_name": "test_db",
            "schema_default": "dbo"
        }
        validated = self.handler.validate_metadata(metadata)
        self.assertEqual(validated, metadata)

    def test_missing_database_name(self):
        metadata = {
            "metadata_version": 1,
            "schema_default": "dbo"
        }
        with self.assertRaisesRegex(MetadataValidationError, "database_name"):
            self.handler.validate_metadata(metadata)
            
    def test_empty_database_name(self):
        metadata = {
            "metadata_version": 1,
            "database_name": "",
            "schema_default": "dbo"
        }
        with self.assertRaisesRegex(MetadataValidationError, "should be non-empty"):
            self.handler.validate_metadata(metadata)


class TestPostgreSQLDataSourceHandler(unittest.TestCase):
    def setUp(self):
        self.handler = PostgreSQLDataSourceHandler()
        
    def test_default_metadata_has_public_schema(self):
        defaults = self.handler.get_default_metadata()
        self.assertEqual(defaults["schema_default"], "public")


class TestRLDataSourceHandler(unittest.TestCase):
    def setUp(self):
        self.handler = RLDataSourceHandler()

    def test_valid_metadata(self):
        metadata = {
            "metadata_version": 1,
            "instance_url": "https://rl-catalog.internal/api/"
        }
        validated = self.handler.validate_metadata(metadata)
        self.assertEqual(validated, metadata)

    def test_invalid_url_format(self):
        metadata = {
            "metadata_version": 1,
            "instance_url": "not a url"
        }
        with self.assertRaises(MetadataValidationError):
            self.handler.validate_metadata(metadata)


class TestDatabaseDataSourceHandler(unittest.TestCase):
    def setUp(self):
        self.handler = DatabaseDataSourceHandler()

    def test_inheritance_hierarchy(self):
        self.assertIsInstance(self.handler, BaseDataSourceHandler)
        self.assertIsInstance(SQLDataSourceHandler(), DatabaseDataSourceHandler)
        self.assertIsInstance(PostgreSQLDataSourceHandler(), DatabaseDataSourceHandler)
        self.assertIsInstance(OracleDataSourceHandler(), DatabaseDataSourceHandler)

    def test_abstract_database_handler_has_no_registered_type_codes(self):
        self.assertEqual(DatabaseDataSourceHandler.get_type_codes(), [])

    def test_capabilities_and_sensitive_keys(self):
        caps = self.handler.get_capabilities()
        self.assertTrue(caps["supports_structures"])
        self.assertTrue(caps["supports_fields"])
        self.assertTrue(caps["supports_relations"])
        self.assertTrue(caps["supports_schemas"])

        sensitive = self.handler.get_sensitive_metadata_keys()
        for key in ("password", "secret", "token", "connection_string"):
            self.assertIn(key, sensitive)

        filtered = self.handler.get_display_metadata({
            "metadata_version": 1,
            "database_name": "analytics",
            "password": "leaked",
        })
        self.assertNotIn("password", filtered)
        self.assertEqual(filtered["database_name"], "analytics")

    def test_rejects_additional_properties(self):
        metadata = {
            "metadata_version": 1,
            "database_name": "analytics",
            "host": "10.0.0.5",
        }
        with self.assertRaises(MetadataValidationError):
            self.handler.validate_metadata(metadata)
