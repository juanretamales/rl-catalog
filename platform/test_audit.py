import json
from django.core.exceptions import ValidationError
from core.models import DataSource, DataSourceType
from core.datasource_handlers import DataSourceHandlerRegistry, GenericDataSourceHandler

print("--- 1. Registry ---")
types = DataSourceHandlerRegistry.get_all_registered_types()
print("Registered types:", types)
handler = DataSourceHandlerRegistry.get_handler("inventado")
print("Handler for 'inventado':", type(handler).__name__)

print("\n--- 2. Flujo y 3. GenericDataSourceHandler ---")
print("Caso 1: metadata = None")
metadata_1 = None
if metadata_1 is None:
    metadata_1 = handler.get_default_metadata()
metadata_1 = handler.normalize_metadata(metadata_1)
metadata_1 = handler.validate_metadata(metadata_1)
print("Resultado Caso 1:", metadata_1)

print("Caso 2: metadata = {}")
metadata_2 = {}
metadata_2 = handler.normalize_metadata(metadata_2)
metadata_2 = handler.validate_metadata(metadata_2)
print("Resultado Caso 2:", metadata_2)

print("Caso 3: metadata = {'metadata_version': 1}")
metadata_3 = {"metadata_version": 1}
metadata_3 = handler.normalize_metadata(metadata_3)
metadata_3 = handler.validate_metadata(metadata_3)
print("Resultado Caso 3:", metadata_3)

print("Caso 4: metadata = {'metadata_version': 1, 'otro': 'valor'}")
metadata_4 = {"metadata_version": 1, "otro": "valor"}
metadata_4 = handler.normalize_metadata(metadata_4)
try:
    handler.validate_metadata(metadata_4)
    print("Resultado Caso 4: Válido (¡ERROR! Debería fallar)")
except Exception as e:
    print("Resultado Caso 4 falló correctamente:", type(e).__name__, str(e))

print("\n--- 4. Modelo DataSource (clean) ---")
# Create a dummy type if none exists
dt, created = DataSourceType.objects.get_or_create(
    code="dummy_type",
    defaults={"name": "Dummy"}
)
# Test empty
ds1 = DataSource(name="Test1", data_source_type=dt)
try:
    ds1.clean()
    print("DS1 clean() con metadata=None exitoso. metadata =", ds1.metadata)
except ValidationError as e:
    print("DS1 clean() falló:", e.message_dict)

ds2 = DataSource(name="Test2", data_source_type=dt, metadata={"metadata_version": 1, "otro": "invalido"})
try:
    ds2.clean()
    print("DS2 clean() con metadata inválida exitoso. (¡ERROR! Debería fallar)")
except ValidationError as e:
    print("DS2 clean() falló correctamente:", e.message_dict)

print("\n--- Terminando test_audit.py ---")
