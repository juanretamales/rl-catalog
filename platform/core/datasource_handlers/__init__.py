from .base import BaseDataSourceHandler
from .database import DatabaseDataSourceHandler
from .generic import GenericDataSourceHandler
from .registry import DataSourceHandlerRegistry
from .exceptions import DataSourceHandlerError, MetadataValidationError, HandlerNotRegisteredError

from .types.sql import SQLDataSourceHandler
from .types.postgresql import PostgreSQLDataSourceHandler
from .types.rest_service import RestServiceDataSourceHandler
from .types.oracle import OracleDataSourceHandler
from .types.rl import RLDataSourceHandler
from .types.ai import (
    AIDataSourceHandler,
    AIModelDataSourceHandler,
    AIVolumeDataSourceHandler,
    VectorStoreDataSourceHandler,
    FeatureStoreDataSourceHandler,
    MCPServerDataSourceHandler,
)

# Registrar handlers
DataSourceHandlerRegistry.register(SQLDataSourceHandler)
DataSourceHandlerRegistry.register(PostgreSQLDataSourceHandler)
DataSourceHandlerRegistry.register(RestServiceDataSourceHandler)
DataSourceHandlerRegistry.register(OracleDataSourceHandler)
DataSourceHandlerRegistry.register(RLDataSourceHandler)
DataSourceHandlerRegistry.register(AIModelDataSourceHandler)
DataSourceHandlerRegistry.register(AIVolumeDataSourceHandler)
DataSourceHandlerRegistry.register(VectorStoreDataSourceHandler)
DataSourceHandlerRegistry.register(FeatureStoreDataSourceHandler)
DataSourceHandlerRegistry.register(MCPServerDataSourceHandler)

__all__ = [
    'BaseDataSourceHandler',
    'DatabaseDataSourceHandler',
    'GenericDataSourceHandler',
    'DataSourceHandlerRegistry',
    'DataSourceHandlerError',
    'MetadataValidationError',
    'HandlerNotRegisteredError',
]
