"""
Script de prueba y demostración del Sistema de Versionado Semántico y Deriva de Esquema (Schema Drift).

Uso:
    python scripts/test_schema_drift_simulation.py

Este script puede ejecutarse incluso con las bases de datos externas apagadas (utiliza SQLite en memoria
o la base de datos configurada si está accesible). Simula el ciclo de vida completo de una tabla:
1. Línea Base (v1.0.0) con volumetría inicial.
2. Evolución Menor (v1.1.0): nuevas columnas, actualización de DDL y crecimiento de filas (+Δ).
3. Cambio Crítico (v2.0.0): columna ausente/accidente en BD, tolerancia a pérdida y generación de conflicto.
4. Restauración Automática: reaparición de la columna en BD sin pérdida de gobernanza histórica.
5. Eliminación de Estructura (DROP TABLE): preservación en archivo histórico para auditoría.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Configurar entorno Django
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Si la base de datos de producción está apagada, usar sqlite temporal para permitir pruebas inmediatas
if not os.environ.get("DATABASE_ENGINE"):
    os.environ["DATABASE_ENGINE"] = "django.db.backends.sqlite3"
    os.environ["DATABASE_NAME"] = ":memory:"

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from django.core.management import call_command
from core.models import (
    User,
    DataSource,
    DataSourceType,
    DataSourceStructure,
    DataSourceField,
    DataSourceStructureSnapshot,
    SchemaConflict,
)
from core.services.schema import SchemaReconciliationService


def run_simulation() -> None:
    print("=" * 80)
    print(" SIMULADOR DE VERSIONADO SEMÁNTICO, DRIFT Y TIME-MACHINE (RL)")
    print("=" * 80)

    # Si se usa base de datos en memoria, ejecutar migraciones
    if os.environ.get("DATABASE_NAME") == ":memory:":
        print("[*] Inicializando base de datos en memoria para prueba...")
        call_command("migrate", "--verbosity=0")

    # --------------------------------------------------------------------------
    # FASE 1: Línea Base Inicial (v1.0.0)
    # --------------------------------------------------------------------------
    print("\n" + "-" * 80)
    print("FASE 1: Ingesta de Línea Base Inicial (v1.0.0)")
    print("-" * 80)

    user, _ = User.objects.get_or_create(username="admin_test", defaults={"email": "admin@rl.local", "is_staff": True})
    ds_type, _ = DataSourceType.objects.get_or_create(code="POSTGRES", defaults={"name": "PostgreSQL"})
    datasource, _ = DataSource.objects.get_or_create(
        code="DS-VENTAS-TEST",
        defaults={
            "name": "Sistema de Ventas y Clientes",
            "data_source_type": ds_type,
            "status": DataSource.Status.PUBLISHED,
            "created_by": user,
        }
    )

    structure, _ = DataSourceStructure.objects.get_or_create(
        datasource=datasource,
        name="clientes",
        kind=DataSourceStructure.Kind.TABLE,
        defaults={"display_name": "Clientes", "path": "public.clientes"}
    )

    payload_v1 = [
        {"name": "id", "type": "BIGINT", "nullable": False, "is_pk": True, "description": "PK de cliente"},
        {"name": "nombre", "type": "VARCHAR(150)", "nullable": False, "is_pk": False, "description": "Nombre legal"},
        {"name": "email", "type": "VARCHAR(255)", "nullable": True, "is_pk": False, "description": "Correo de contacto"},
        {"name": "telefono", "type": "VARCHAR(30)", "nullable": True, "is_pk": False, "description": "Teléfono registrado"},
    ]

    res_1 = SchemaReconciliationService.reconcile(
        structure=structure,
        incoming_fields=payload_v1,
        incoming_row_count=10000,
        incoming_size_bytes=1048576,  # 1 MB
    )

    # Simulamos que un Data Steward entra al catálogo y agrega documentación de negocio a 'email'
    field_email = structure.fields.get(name="email")
    field_email.description = "Documentación Humana: Correo verificado por área de Fraude y Riesgo."
    field_email.save(update_fields=["description"])

    structure.refresh_from_db()
    print(f"[OK] Versión asignada: {structure.current_version}")
    print(f"[OK] Columnas activas: {structure.fields.count()}")
    print(f"[OK] Snapshot inicial creado: {res_1['summary']}")
    assert structure.current_version == "v1.0.0", "Error: Versión inicial debe ser v1.0.0"

    # --------------------------------------------------------------------------
    # FASE 2: Evolución Menor (v1.1.0) - Adición de Columnas y Volumetría
    # --------------------------------------------------------------------------
    print("\n" + "-" * 80)
    print("FASE 2: Evolución en BD (+2 Columnas, DDL actualizado y +5,500 filas)")
    print("-" * 80)

    payload_v2 = [
        {"name": "id", "type": "BIGINT", "nullable": False, "is_pk": True, "description": "PK de cliente"},
        {"name": "nombre", "type": "VARCHAR(150)", "nullable": False, "is_pk": False, "description": "Nombre legal"},
        {"name": "email", "type": "VARCHAR(255)", "nullable": True, "is_pk": False, "description": "DDL: email corporativo"},
        {"name": "telefono", "type": "VARCHAR(30)", "nullable": True, "is_pk": False, "description": "DDL: teléfono móvil E.164"},
        # 2 Columnas nuevas:
        {"name": "is_vip", "type": "BOOLEAN", "nullable": False, "is_pk": False, "description": "Indica cliente VIP"},
        {"name": "score_crediticio", "type": "INTEGER", "nullable": True, "is_pk": False, "description": "Puntaje de crédito"},
    ]

    res_2 = SchemaReconciliationService.reconcile(
        structure=structure,
        incoming_fields=payload_v2,
        incoming_row_count=15500,     # +5,500 filas
        incoming_size_bytes=1600000,
    )

    structure.refresh_from_db()
    field_email.refresh_from_db()
    field_tel = structure.fields.get(name="telefono")

    print(f"[OK] Nueva versión calculada (SemVer Minor): {structure.current_version}")
    print(f"[OK] Resumen del Diff: {res_2['summary']}")
    print(f"[OK] Delta de filas: +{res_2['delta_rows']:,} filas")
    print(f"[OK] Comentario DDL de 'telefono' actualizado: '{field_tel.source_description}'")
    print(f"[OK] Documentación de Negocio en 'email' PRESERVADA: '{field_email.description}'")

    assert structure.current_version == "v1.1.0", "Error: Versión debió avanzar a v1.1.0"
    assert "Fraude y Riesgo" in field_email.description, "Error: Se sobreescribió la documentación de negocio!"
    assert res_2["delta_rows"] == 5500, "Error: Delta de filas incorrecto"

    # --------------------------------------------------------------------------
    # FASE 3: Cambio Crítico (v2.0.0) - Columna Ausente (Accidente / Rollback)
    # --------------------------------------------------------------------------
    print("\n" + "-" * 80)
    print("FASE 3: Cambio Crítico (Columna 'telefono' no viene en el escaneo - Rollback/DROP)")
    print("-" * 80)

    # Payload sin 'telefono'
    payload_v3 = [f for f in payload_v2 if f["name"] != "telefono"]

    res_3 = SchemaReconciliationService.reconcile(
        structure=structure,
        incoming_fields=payload_v3,
        incoming_row_count=15700,
        incoming_size_bytes=1610000,
    )

    structure.refresh_from_db()
    field_tel.refresh_from_db()
    conflict_count = SchemaConflict.objects.filter(structure=structure, status=SchemaConflict.Status.PENDING).count()

    print(f"[OK] Nueva versión calculada (SemVer Major / Breaking): {structure.current_version}")
    print(f"[OK] Estado de 'telefono': {field_tel.status} (is_missing_in_source={field_tel.is_missing_in_source})")
    print(f"[OK] Conflicto encolado para resolución en Panel: {conflict_count} conflicto(s) pendiente(s)")
    print("[OK] Cero borrado físico: El registro sigue existiendo en el catálogo con su historial.")

    assert structure.current_version == "v2.0.0", "Error: Versión debió avanzar a v2.0.0"
    assert field_tel.is_missing_in_source is True, "Error: Columna debió marcarse como missing"
    assert conflict_count > 0, "Error: Debió crearse un SchemaConflict"

    # --------------------------------------------------------------------------
    # FASE 4: Restauración Automática (Accidente Resuelto en BD)
    # --------------------------------------------------------------------------
    print("\n" + "-" * 80)
    print("FASE 4: Restauración Automática (El DBA reincorpora 'telefono')")
    print("-" * 80)

    # Volvemos a enviar payload_v2 con 'telefono'
    res_4 = SchemaReconciliationService.reconcile(
        structure=structure,
        incoming_fields=payload_v2,
        incoming_row_count=16000,
        incoming_size_bytes=1650000,
    )

    field_tel.refresh_from_db()
    resolved_conflict = SchemaConflict.objects.filter(
        structure=structure, field_name="telefono", status=SchemaConflict.Status.RESOLVED
    ).first()

    print(f"[OK] Estado de 'telefono' tras restauración: {field_tel.status}")
    print(f"[OK] ¿Sigue marcado como missing?: {field_tel.is_missing_in_source}")
    print(f"[OK] Conflicto resuelto automáticamente: {resolved_conflict is not None}")
    assert field_tel.status == DataSourceField.Status.ACTIVE
    assert field_tel.is_missing_in_source is False

    # --------------------------------------------------------------------------
    # FASE 5: Eliminación de Estructura (DROP TABLE) y Time-Machine
    # --------------------------------------------------------------------------
    print("\n" + "-" * 80)
    print("FASE 5: Eliminación de Estructura (DROP TABLE) y Consulta Time-Machine")
    print("-" * 80)

    res_5 = SchemaReconciliationService.reconcile(
        structure=structure,
        incoming_fields=[],
        is_dropped_in_source=True,
    )

    structure.refresh_from_db()
    print(f"[OK] Estado de la tabla: {structure.status}")
    print(f"[OK] Marcada como eliminada en origen: {structure.is_dropped_in_source} (Fecha: {structure.dropped_at})")

    # Consultar snapshots de Time-Machine
    snapshots = DataSourceStructureSnapshot.objects.filter(structure=structure).order_by("created_at")
    print(f"\n[*] Historial Time-Machine registrado ({snapshots.count()} versiones):")
    for s in snapshots:
        print(f"   [{s.version_label}] - {s.get_change_type_display()} | Filas: {s.row_count or 0:,} (delta {s.delta_rows:+,}) | {s.change_summary}")

    print("\n" + "=" * 80)
    print(" ¡TODAS LAS PRUEBAS DE VERSIONADO Y DRIFT FINALIZARON EXITOSAMENTE!")
    print("=" * 80)


if __name__ == "__main__":
    run_simulation()
