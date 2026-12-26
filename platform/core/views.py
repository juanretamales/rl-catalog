from django.shortcuts import render

# Create your views here.
from rest_framework import status, viewsets
from django.contrib.auth import login
from drf_spectacular.utils import extend_schema
from knox.views import LoginView as KnoxLoginView
from rest_framework.permissions import IsAuthenticated
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.openapi import AutoSchema
from api.permissions import IsAdminOrReadOnly, IsStaffOrReadOnly
from core.models import (
    DataSourceType,
    DataSource,
    GovernanceRole,
    DataSourceResponsibilityAssignment,
    ContributionRole,
    DataSourceContribution,
    DataSourceAttachment,
    ArtifactRole,
    Artifact,
    DataSourcePermissionGrant,
    DataSourcePermissionEvent,
    DataSourceRelation,
    ArtifactRelation,
    # DataSourceAccess,
    # DataSourceAccessRelation,
    # AccessRequest,
    # AccessRequestComment,
    # Attachment,
    # AuditLog
)
from core.serializers import (
    DataSourceTypeSerializer,
    DataSourceSerializer,
    GovernanceRoleSerializer,
    DataSourceResponsibilityAssignmentSerializer,
    ContributionRoleSerializer,
    DataSourceContributionSerializer,
    DataSourceAttachmentSerializer,
    ArtifactRoleSerializer,
    ArtifactSerializer,
    DataSourcePermissionGrantSerializer,
    DataSourcePermissionEventSerializer,
    DataSourceRelationSerializer,
    ArtifactRelationSerializer,
)

class DataSourceTypeViewSet(viewsets.ModelViewSet):
    queryset = DataSourceType.objects.all()
    serializer_class = DataSourceTypeSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourceViewSet(viewsets.ModelViewSet):
    queryset = DataSource.objects.all()
    serializer_class = DataSourceSerializer
    permission_classes = [IsStaffOrReadOnly]

class GovernanceRoleViewSet(viewsets.ModelViewSet):
    queryset = GovernanceRole.objects.all()
    serializer_class = GovernanceRoleSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourceResponsibilityAssignmentViewSet(viewsets.ModelViewSet):
    queryset = DataSourceResponsibilityAssignment.objects.all()
    serializer_class = DataSourceResponsibilityAssignmentSerializer
    permission_classes = [IsStaffOrReadOnly]

class ContributionRoleViewSet(viewsets.ModelViewSet):
    queryset = ContributionRole.objects.all()
    serializer_class = ContributionRoleSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourceContributionViewSet(viewsets.ModelViewSet):
    queryset = DataSourceContribution.objects.all()
    serializer_class = DataSourceContributionSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourceAttachmentViewSet(viewsets.ModelViewSet):
    queryset = DataSourceAttachment.objects.all()
    serializer_class = DataSourceAttachmentSerializer
    permission_classes = [IsStaffOrReadOnly]

class ArtifactRoleViewSet(viewsets.ModelViewSet):
    queryset = ArtifactRole.objects.all()
    serializer_class = ArtifactRoleSerializer
    permission_classes = [IsStaffOrReadOnly]

class ArtifactViewSet(viewsets.ModelViewSet):
    queryset = Artifact.objects.all()
    serializer_class = ArtifactSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourcePermissionGrantViewSet(viewsets.ModelViewSet):
    queryset = DataSourcePermissionGrant.objects.all()
    serializer_class = DataSourcePermissionGrantSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourcePermissionEventViewSet(viewsets.ModelViewSet):
    queryset = DataSourcePermissionEvent.objects.all()
    serializer_class = DataSourcePermissionEventSerializer
    permission_classes = [IsStaffOrReadOnly]

class DataSourceRelationViewSet(viewsets.ModelViewSet):
    queryset = DataSourceRelation.objects.all()
    serializer_class = DataSourceRelationSerializer
    permission_classes = [IsStaffOrReadOnly]

class ArtifactRelationViewSet(viewsets.ModelViewSet):
    queryset = ArtifactRelation.objects.all()
    serializer_class = ArtifactRelationSerializer
    permission_classes = [IsStaffOrReadOnly]

from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes
from rest_framework import permissions, viewsets

from core.models import DataSource
from .serializers import DataSourceFilteredSerializer


class DataSourceFilteredViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.AllowAny]
    serializer_class = DataSourceFilteredSerializer

    ordering_fields = ["id", "name", "created_at", "status"]
    ordering = ["-created_at"]

    @extend_schema(
        parameters=[
            OpenApiParameter("id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("search", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False, description="Búsqueda simple en name, description y content."),
            OpenApiParameter("status", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("data_source_type_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("licence_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("asset_level_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("created_by_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("organization_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("organization_code", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("domain_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("domain_code", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("tag_id", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("tag_name", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("format", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("ordering", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
        ],
        summary="Listado de DataSources",
        description="Lista DataSources con filtros exactos y búsqueda simple por texto.",
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        params = self.request.query_params

        qs = (
            DataSource.objects
            .select_related(
                "data_source_type",
                "licence",
                "asset_level",
                "created_by",
            )
            .prefetch_related(
                "tags",
                "DataSourceDomains_domain_links__domain",
                "DataSourceDomains_organization_links__organization",
            )
            .order_by("-created_at")
        )

        # Visibilidad
        # Ojo: staff también es authenticated, así que staff debe evaluarse primero.
        if user.is_authenticated and user.is_staff:
            qs = qs.exclude(status=DataSource.Status.DELETED)
        elif user.is_authenticated:
            qs = qs.filter(
                Q(status=DataSource.Status.PUBLISHED) |
                Q(status=DataSource.Status.DRAFT, created_by=user)
            )
        else:
            qs = qs.filter(status=DataSource.Status.PUBLISHED)

        # Filtros exactos
        datasource_id = params.get("id")
        status_value = params.get("status")
        data_source_type_id = params.get("data_source_type_id")
        licence_id = params.get("licence_id")
        asset_level_id = params.get("asset_level_id")
        created_by_id = params.get("created_by_id")

        organization_id = params.get("organization_id")
        organization_code = params.get("organization_code")
        domain_id = params.get("domain_id")
        domain_code = params.get("domain_code")
        tag_id = params.get("tag_id")
        tag_name = params.get("tag_name")

        format_value = params.get("format")
        search = (params.get("search") or "").strip()
        ordering = params.get("ordering")

        if datasource_id:
            qs = qs.filter(id=datasource_id)

        if status_value:
            qs = qs.filter(status=status_value)

        if data_source_type_id:
            qs = qs.filter(data_source_type_id=data_source_type_id)

        if licence_id:
            qs = qs.filter(licence_id=licence_id)

        if asset_level_id:
            qs = qs.filter(asset_level_id=asset_level_id)

        if created_by_id:
            qs = qs.filter(created_by_id=created_by_id)

        if organization_id:
            qs = qs.filter(
                DataSourceDomains_organization_links__organization_id=organization_id
            )

        if organization_code:
            qs = qs.filter(
                DataSourceDomains_organization_links__organization__code=organization_code
            )

        if domain_id:
            qs = qs.filter(
                DataSourceDomains_domain_links__domain_id=domain_id
            )

        if domain_code:
            qs = qs.filter(
                DataSourceDomains_domain_links__domain__code=domain_code
            )

        if tag_id:
            qs = qs.filter(tags__id=tag_id)

        if tag_name:
            qs = qs.filter(tags__name__icontains=tag_name)

        if format_value:
            qs = qs.filter(metadata__format__iexact=format_value)

        # Búsqueda simple v1
        if search:
            qs = qs.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search) |
                Q(content__icontains=search)
            )

        qs = qs.distinct()

        # Orden controlado
        allowed_ordering = {"id", "-id", "name", "-name", "created_at", "-created_at", "status", "-status"}
        if ordering in allowed_ordering:
            qs = qs.order_by(ordering)

        return qs