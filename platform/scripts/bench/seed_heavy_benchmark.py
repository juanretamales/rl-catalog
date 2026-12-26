"""Generador de dataset sintético pesado para Benchmark Fase 6 (solo BD dedicada `rl_bench`).

Guarda de seguridad: exige `DATABASE_NAME=rl_bench` para nunca tocar `rl_catalog_db`.
Crea:
- 10 organizaciones, 10 dominios, 20 usuarios, 5 grupos de acceso
- 500 DataSources (PUB, INT, IOR, RSI, RES) con permisos, responsabilidades y 1,000 relaciones
- 10,000 DataSourceStructure
- 250,000 DataSourceField
"""

import os
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

if os.getenv("DATABASE_NAME") != "rl_bench":
    print("[ABORT] Define DATABASE_NAME=rl_bench para ejecutar este benchmark.", file=sys.stderr)
    sys.exit(1)

import django  # noqa: E402

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.management import call_command  # noqa: E402
from django.db import connection, transaction  # noqa: E402
from django.utils import timezone  # noqa: E402

from core.models import (  # noqa: E402
    AccessGroup,
    AccessGroupMember,
    DataDomain,
    DataSource,
    DataSourceDomain,
    DataSourceField,
    DataSourceOrganization,
    DataSourcePermissionGrant,
    DataSourceRelation,
    DataSourceResponsibilityAssignment,
    DataSourceStructure,
    DataSourceType,
    GovernanceRole,
    Organization,
    OrganizationRole,
    Tag,
    User,
    UserOrganizationMembership,
    VisibilityLevel,
)


def ensure_database_exists():
    import psycopg
    from django.conf import settings

    cfg = settings.DATABASES["default"]
    with psycopg.connect(
        host=cfg["HOST"],
        port=cfg["PORT"],
        user=cfg["USER"],
        password=cfg["PASSWORD"],
        dbname="postgres",
        autocommit=True,
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = 'rl_bench'")
            if not cur.fetchone():
                cur.execute("CREATE DATABASE rl_bench")
                print("[DB] Base de datos 'rl_bench' creada.")
            else:
                print("[DB] Base de datos 'rl_bench' ya existe.")


def main():
    t_start = time.time()
    ensure_database_exists()
    connection.close()

    print("[1/5] Aplicando migraciones en rl_bench...")
    call_command("migrate", verbosity=0)

    if DataSourceField.objects.count() >= 250_000:
        print(
            f"[SKIP] Dataset ya poblado: DS={DataSource.objects.count()}, "
            f"Struct={DataSourceStructure.objects.count()}, Fields={DataSourceField.objects.count()}"
        )
        return

    print("[2/5] Creando catálogos base (organizaciones, visibilidades, usuarios, grupos)...")
    now = timezone.now()
    today = now.date()

    orgs = [
        Organization.objects.get_or_create(code=f"ORG_{i:02d}", defaults={"name": f"Organización {i:02d}"})[0]
        for i in range(1, 11)
    ]
    domains = [
        DataDomain.objects.get_or_create(code=f"DOM_{i:02d}", defaults={"name": f"Dominio Clientes {i:02d}"})[0]
        for i in range(1, 11)
    ]
    ds_type, _ = DataSourceType.objects.get_or_create(code="postgresql", defaults={"name": "PostgreSQL"})
    org_role, _ = OrganizationRole.objects.get_or_create(code="MEMBER", defaults={"name": "Miembro"})
    gov_role, _ = GovernanceRole.objects.get_or_create(code="DATA_STEWARD", defaults={"name": "Data Steward"})

    vis_levels = {}
    for code, name in [
        ("PUB", "Público"),
        ("INT", "Interno"),
        ("IOR", "Inter-Organizacional"),
        ("RSI", "Restringido Interno"),
        ("RES", "Restringido"),
    ]:
        vis_levels[code], _ = VisibilityLevel.objects.get_or_create(code=code, defaults={"name": name})

    admin, created = User.objects.get_or_create(
        username="bench_admin",
        defaults={"email": "bench_admin@rl.local", "is_staff": True, "is_superuser": True, "login_habilitado": True},
    )
    if created:
        admin.set_password("BenchPass123!")
        admin.save()

    readers = []
    for i in range(1, 20):
        u, cr = User.objects.get_or_create(
            username=f"bench_user_{i:02d}",
            defaults={"email": f"bench_{i:02d}@rl.local", "is_staff": False, "login_habilitado": True},
        )
        if cr:
            u.set_password("BenchPass123!")
            u.save()
        readers.append(u)
        UserOrganizationMembership.objects.get_or_create(
            user=u,
            organization=orgs[i % len(orgs)],
            defaults={"organization_role": org_role, "is_primary": True, "status": "ACTIVE"},
        )

    groups = []
    for g_idx in range(1, 6):
        grp, _ = AccessGroup.objects.get_or_create(code=f"GRP_{g_idx:02d}", defaults={"name": f"Grupo {g_idx:02d}"})
        groups.append(grp)
        for u in readers[g_idx::5]:
            AccessGroupMember.objects.get_or_create(
                group=grp, user=u, defaults={"status": "ACTIVE", "valid_from": today}
            )

    tags = [Tag.objects.get_or_create(name=f"tag_{i:02d}")[0] for i in range(1, 11)]

    print("[3/5] Creando 500 DataSources + vínculos + permisos...")
    vis_cycle = ["PUB", "INT", "IOR", "RSI", "RES"]
    ds_objs = []
    for i in range(1, 501):
        vcode = vis_cycle[i % len(vis_cycle)]
        ds_objs.append(
            DataSource(
                code=f"DS-BENCH-{i:04d}",
                name=f"Repositorio Clientes & Ventas {i:04d}" if i % 3 == 0 else f"Tabla Analítica Core {i:04d}",
                description=f"Dataset sintético de benchmark #{i} para evaluación de rendimiento y visibilidad {vcode}.",
                status=DataSource.Status.PUBLISHED,
                visibility_level=vis_levels[vcode],
                data_source_type=ds_type,
                created_by=admin,
            )
        )
    DataSource.objects.bulk_create(ds_objs, batch_size=500, ignore_conflicts=True)
    all_ds = list(DataSource.objects.filter(code__startswith="DS-BENCH-").order_by("id"))

    ds_orgs, ds_doms, grants, resps = [], [], [], []
    for idx, ds in enumerate(all_ds):
        ds_orgs.append(DataSourceOrganization(datasource=ds, organization=orgs[idx % len(orgs)], relation_type="OWNER", is_primary=True))
        ds_doms.append(DataSourceDomain(datasource=ds, domain=domains[idx % len(domains)], is_primary=True))
        if idx % 2 == 0:
            grants.append(
                DataSourcePermissionGrant(
                    datasource=ds,
                    subject_user=readers[idx % len(readers)],
                    permission=DataSourcePermissionGrant.Permission.READ,
                    status=DataSourcePermissionGrant.Status.ACTIVE,
                    valid_from=now,
                )
            )
        if idx % 3 == 0:
            grants.append(
                DataSourcePermissionGrant(
                    datasource=ds,
                    subject_group=groups[idx % len(groups)],
                    permission=DataSourcePermissionGrant.Permission.READ,
                    status=DataSourcePermissionGrant.Status.ACTIVE,
                    valid_from=now,
                )
            )
        if idx % 4 == 0:
            resps.append(
                DataSourceResponsibilityAssignment(
                    datasource=ds,
                    user=readers[(idx + 1) % len(readers)],
                    role=gov_role,
                    valid_from=now,
                )
            )

    DataSourceOrganization.objects.bulk_create(ds_orgs, batch_size=1000, ignore_conflicts=True)
    DataSourceDomain.objects.bulk_create(ds_doms, batch_size=1000, ignore_conflicts=True)
    DataSourcePermissionGrant.objects.bulk_create(grants, batch_size=1000, ignore_conflicts=True)
    DataSourceResponsibilityAssignment.objects.bulk_create(resps, batch_size=1000, ignore_conflicts=True)

    # 1,000 relaciones de linaje
    rels = []
    for idx in range(len(all_ds)):
        src = all_ds[idx]
        dst1 = all_ds[(idx + 1) % len(all_ds)]
        dst2 = all_ds[(idx + 7) % len(all_ds)]
        if src.id != dst1.id:
            rels.append(DataSourceRelation(from_datasource=src, to_datasource=dst1, relation_type=DataSourceRelation.RelationType.DERIVED_FROM, created_by=admin))
        if src.id != dst2.id:
            rels.append(DataSourceRelation(from_datasource=src, to_datasource=dst2, relation_type=DataSourceRelation.RelationType.PRODUCES, created_by=admin))
    DataSourceRelation.objects.bulk_create(rels, batch_size=1000, ignore_conflicts=True)

    print("[4/5] Creando 10,000 DataSourceStructure...")
    struct_objs = []
    for ds in all_ds:
        for s_idx in range(1, 21):
            struct_objs.append(
                DataSourceStructure(
                    datasource=ds,
                    name=f"tbl_cliente_fact_{s_idx:02d}" if s_idx % 4 == 0 else f"tbl_metrica_{s_idx:02d}",
                    path=f"public.{ds.code.lower()}.tbl_{s_idx:02d}",
                    kind=DataSourceStructure.Kind.TABLE,
                    created_by=admin,
                )
            )
    DataSourceStructure.objects.bulk_create(struct_objs, batch_size=2000)
    all_structs = list(DataSourceStructure.objects.order_by("id").values_list("id", flat=True))

    print(f"[5/5] Creando 250,000 DataSourceField ({len(all_structs)} estructuras x 25 campos)...")
    field_types = [
        DataSourceField.DataType.INTEGER,
        DataSourceField.DataType.STRING,
        DataSourceField.DataType.FLOAT,
        DataSourceField.DataType.DATETIME,
        DataSourceField.DataType.BOOLEAN,
    ]
    batch = []
    total_inserted = 0
    for s_id in all_structs:
        for f_idx in range(1, 26):
            batch.append(
                DataSourceField(
                    structure_id=s_id,
                    name=f"col_cliente_id_{f_idx:02d}" if f_idx == 1 else f"col_attr_{f_idx:02d}",
                    data_type=field_types[f_idx % len(field_types)],
                    is_nullable=(f_idx != 1),
                    is_primary_key=(f_idx == 1),
                    is_foreign_key=(f_idx == 2),
                    sort_order=f_idx,
                    source_description=f"Columna sintética #{f_idx} para benchmark.",
                    created_by=admin,
                )
            )
            if len(batch) >= 10_000:
                DataSourceField.objects.bulk_create(batch, batch_size=5000)
                total_inserted += len(batch)
                batch.clear()
                if total_inserted % 50_000 == 0:
                    print(f"   -> {total_inserted:,} campos insertados...")
    if batch:
        DataSourceField.objects.bulk_create(batch, batch_size=5000)
        total_inserted += len(batch)

    elapsed = time.time() - t_start
    print(
        f"[SEED BENCHMARK OK] {elapsed:.1f}s | "
        f"DS={DataSource.objects.count():,}, Struct={DataSourceStructure.objects.count():,}, "
        f"Fields={DataSourceField.objects.count():,}, Rels={DataSourceRelation.objects.count():,}"
    )


if __name__ == "__main__":
    main()
