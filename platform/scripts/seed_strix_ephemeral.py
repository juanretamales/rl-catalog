"""Seed efímero y desechable para pruebas de seguridad con Strix en Docker.

Guarda de seguridad: solo se ejecuta cuando `STRIX_EPHEMERAL_ENV=1`.
Crea cuentas demo y activos con distintos niveles de visibilidad (IOR, RSI, RES)
para que Strix pueda probar BOLA/IDOR, escalación Site->Panel e integración Probe.
"""

import os
import sys
from pathlib import Path
import django

if os.getenv("STRIX_EPHEMERAL_ENV") != "1":
    print("[ABORT] seed_strix_ephemeral.py solo puede ejecutarse con STRIX_EPHEMERAL_ENV=1.", file=sys.stderr)
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import (  # noqa: E402
    DataSource,
    DataSourceOrganization,
    DataSourceType,
    RLProbeNode,
    Organization,
    OrganizationRole,
    User,
    UserOrganizationMembership,
    VisibilityLevel,
)


def main():
    org_a, _ = Organization.objects.get_or_create(
        code="STRIX_ORG_A",
        defaults={"name": "Organización Demo A"},
    )
    org_b, _ = Organization.objects.get_or_create(
        code="STRIX_ORG_B",
        defaults={"name": "Organización Demo B"},
    )
    org_role, _ = OrganizationRole.objects.get_or_create(
        code="MEMBER",
        defaults={"name": "Miembro"},
    )

    vis_ior, _ = VisibilityLevel.objects.get_or_create(code="IOR", defaults={"name": "Público / Institucional"})
    vis_rsi, _ = VisibilityLevel.objects.get_or_create(code="RSI", defaults={"name": "Interno"})
    vis_res, _ = VisibilityLevel.objects.get_or_create(code="RES", defaults={"name": "Restringido"})

    ds_type, _ = DataSourceType.objects.get_or_create(
        code="postgresql",
        defaults={"name": "PostgreSQL"},
    )

    def ensure_user(username, is_staff=False, org=None):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": f"{username}@strix.local",
                "is_staff": is_staff,
                "is_superuser": is_staff,
                "login_habilitado": True,
                "organization": org.name if org else "",
            },
        )
        if created:
            user.set_password("StrixDemoPass123!")
            user.save()
        if org is not None:
            UserOrganizationMembership.objects.get_or_create(
                user=user,
                organization=org,
                defaults={
                    "organization_role": org_role,
                    "is_primary": True,
                    "status": UserOrganizationMembership.Status.ACTIVE,
                },
            )
        return user

    admin = ensure_user("strix_admin", is_staff=True, org=org_a)
    ensure_user("strix_steward_a", is_staff=False, org=org_a)
    ensure_user("strix_reader_b", is_staff=False, org=org_b)

    for code, name, vis in [
        ("DS-STRIX-IOR", "Dataset Público Strix", vis_ior),
        ("DS-STRIX-RSI", "Dataset Interno Strix", vis_rsi),
        ("DS-STRIX-RES", "Dataset Restringido Org A", vis_res),
    ]:
        ds, _ = DataSource.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "description": f"Activo efímero de prueba Strix ({vis.code}).",
                "status": DataSource.Status.PUBLISHED,
                "visibility_level": vis,
                "data_source_type": ds_type,
                "created_by": admin,
            },
        )
        DataSourceOrganization.objects.get_or_create(
            datasource=ds,
            organization=org_a,
            defaults={
                "relation_type": DataSourceOrganization.RelationType.OWNER,
                "is_primary": True,
            },
        )

    RLProbeNode.objects.get_or_create(
        code="strix-probe-ephemeral",
        defaults={
            "name": "Strix Ephemeral Probe",
            "base_url": "http://strix-probe:8080",
            "probe_id": "probe-strix-ephemeral",
            "key_id": "strix-key-1",
            "status": RLProbeNode.Status.ACTIVE,
        },
    )
    print("[SEED OK] Entorno efímero Strix inicializado (strix_admin, strix_steward_a, strix_reader_b).")


if __name__ == "__main__":
    main()
