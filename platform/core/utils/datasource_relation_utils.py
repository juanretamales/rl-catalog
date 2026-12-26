from core.models import DataSourceDomain, DataSourceOrganization
from django.db.models import Q
from django.utils import timezone


def sync_datasource_organizations(datasource, organizations):
    """
    Sincroniza las organizaciones asociadas a un DataSource.

    Proposito:
    Mantener las relaciones existentes cuando siguen seleccionadas, en vez de
    borrar y recrear todo. Esto evita perder metadata propia de la relacion,
    como `relation_type` o `is_primary`.

    Args:
        datasource:
            DataSource a sincronizar.
        organizations:
            Iterable de instancias Organization seleccionadas.
    """
    selected_organization_ids = {organization.id for organization in organizations}

    DataSourceOrganization.objects.filter(datasource=datasource).exclude(
        organization_id__in=selected_organization_ids
    ).delete()

    existing_organization_ids = set(
        DataSourceOrganization.objects.filter(datasource=datasource)
        .values_list("organization_id", flat=True)
    )

    for organization in organizations:
        if organization.id not in existing_organization_ids:
            DataSourceOrganization.objects.create(
                datasource=datasource,
                organization=organization,
            )


def sync_datasource_domains(datasource, domains):
    """
    Sincroniza los dominios asociados a un DataSource.

    Proposito:
    Mantener las relaciones existentes cuando siguen seleccionadas, en vez de
    borrar y recrear todo. Esto evita perder metadata propia de la relacion,
    como `is_primary`.

    Args:
        datasource:
            DataSource a sincronizar.
        domains:
            Iterable de instancias DataDomain seleccionadas.
    """
    selected_domain_ids = {domain.id for domain in domains}

    DataSourceDomain.objects.filter(datasource=datasource).exclude(
        domain_id__in=selected_domain_ids
    ).delete()

    existing_domain_ids = set(
        DataSourceDomain.objects.filter(datasource=datasource)
        .values_list("domain_id", flat=True)
    )

    for domain in domains:
        if domain.id not in existing_domain_ids:
            DataSourceDomain.objects.create(
                datasource=datasource,
                domain=domain,
            )

def assign_initial_owner(datasource, user):
    """
    Asigna al usuario creador como Owner inicial del DataSource.
    Verifica si ya existe un owner activo para no duplicar en caso de uso administrativo avanzado posterior.
    """
    from core.models import GovernanceRole, DataSourceResponsibilityAssignment
    
    now = timezone.now()
    has_owner = DataSourceResponsibilityAssignment.objects.filter(
        datasource=datasource,
        role__code="DATA_OWNER",
        revoked_at__isnull=True,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).exists()
    
    if not has_owner:
        owner_role = GovernanceRole.objects.filter(code="DATA_OWNER").first()
        if owner_role:
            DataSourceResponsibilityAssignment.objects.create(
                datasource=datasource,
                user=user,
                role=owner_role,
                assigned_by=user,
                reason="Asignación automática como creador del activo de datos."
            )
