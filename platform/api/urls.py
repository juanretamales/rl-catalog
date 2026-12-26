from django.urls import path, include
from rest_framework.routers import DefaultRouter

from api.viewsets import (
    UserViewSet,
    TagViewSet,
    OrganizationViewSet,
    DataDomainViewSet,
    DataSourceViewSet,
    DataSourceTypeViewSet,
    DataSourceStructureViewSet,
    DataSourceFieldViewSet,
    DataSourceRelationViewSet,
    DataSourceAttachmentViewSet,
    DataSourceContributionViewSet,
    DataSourceResponsibilityAssignmentViewSet,
    DataSourcePermissionGrantViewSet,
    DataSourcePermissionEventViewSet,
    DataSourceAccessEventViewSet,
    DataSourceOrganizationViewSet,
    DataSourceDomainViewSet,
    ArtifactViewSet,
    ArtifactRelationViewSet,
    ArtifactRoleViewSet,
    ContributionRoleViewSet,
    ClassificationViewSet,
    ClassificationOptionViewSet,
    DataSourceClassificationViewSet,
    DataSourceFieldClassificationViewSet,
    GovernanceRoleViewSet,
    GovernanceGroupViewSet,
    GovernanceGroupMemberViewSet,
    LicenceViewSet,
    VisibilityLevelViewSet,
    GlossaryViewSet,
    GlossaryTermViewSet,
    PublicShareLinkViewSet,
    RLProbeNodeViewSet,
    DataSourceProbeLinkViewSet,
    DataSourceProbeUserViewSet,
    AccessRequestViewSet,
    DataSourceHealthMetricViewSet,
    DataQualityMetricViewSet,
)
from api.views import OrganizationTreeView, MeView, GlobalSearchAPIView

from api.views import LoginView, LogoutView, LogoutAllView
from api.probe_enrollment_views import (
    ProbeEnrollView,
    ProbeRotateKeyView,
    ProbeKeyringView,
)
from api.schema_sync_views import ProbeSchemaSyncView

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="users")
router.register(r"tags", TagViewSet, basename="tags")
router.register(r"organizations", OrganizationViewSet, basename="organizations")
router.register(r"datadomains", DataDomainViewSet, basename="datadomains")
router.register(r"datasources", DataSourceViewSet, basename="datasources")
router.register(r"datasourcetypes", DataSourceTypeViewSet, basename="datasourcetypes")
router.register(r"datasourcestructures", DataSourceStructureViewSet, basename="datasourcestructures")
router.register(r"datasourcefields", DataSourceFieldViewSet, basename="datasourcefields")
router.register(r"datasourcerelations", DataSourceRelationViewSet, basename="datasourcerelations")
router.register(r"datasourceattachments", DataSourceAttachmentViewSet, basename="datasourceattachments")
router.register(r"datasourcecontributions", DataSourceContributionViewSet, basename="datasourcecontributions")
router.register(r"datasourceresponsibilityassignments", DataSourceResponsibilityAssignmentViewSet, basename="datasourceresponsibilityassignments")
router.register(r"datasourcepermissiongrants", DataSourcePermissionGrantViewSet, basename="datasourcepermissiongrants")
router.register(r"datasourcepermissionevents", DataSourcePermissionEventViewSet, basename="datasourcepermissionevents")
router.register(r"datasourceaccessevents", DataSourceAccessEventViewSet, basename="datasourceaccessevents")
router.register(r"datasourceorganizations", DataSourceOrganizationViewSet, basename="datasourceorganizations")
router.register(r"datasourcedomains", DataSourceDomainViewSet, basename="datasourcedomains")
router.register(r"artifacts", ArtifactViewSet, basename="artifacts")
router.register(r"artifactrelations", ArtifactRelationViewSet, basename="artifactrelations")
router.register(r"artifactroles", ArtifactRoleViewSet, basename="artifactroles")
router.register(r"contributionroles", ContributionRoleViewSet, basename="contributionroles")
router.register(r"classifications", ClassificationViewSet, basename="classifications")
router.register(r"classificationoptions", ClassificationOptionViewSet, basename="classificationoptions")
router.register(r"datasourceclassifications", DataSourceClassificationViewSet, basename="datasourceclassifications")
router.register(r"datasourcefieldclassifications", DataSourceFieldClassificationViewSet, basename="datasourcefieldclassifications")
router.register(r"governanceroles", GovernanceRoleViewSet, basename="governanceroles")
router.register(r"governancegroups", GovernanceGroupViewSet, basename="governancegroups")
router.register(r"governancegroupmembers", GovernanceGroupMemberViewSet, basename="governancegroupmembers")
router.register(r"licences", LicenceViewSet, basename="licences")
router.register(r"visibilitylevels", VisibilityLevelViewSet, basename="visibilitylevels")
router.register(r"glossaries", GlossaryViewSet, basename="glossaries")
router.register(r"glossaryterms", GlossaryTermViewSet, basename="glossaryterms")
router.register(r"publicsharelinks", PublicShareLinkViewSet, basename="publicsharelinks")
router.register(r"rlprobenodes", RLProbeNodeViewSet, basename="rlprobenodes")
router.register(r"datasourceprobelinks", DataSourceProbeLinkViewSet, basename="datasourceprobelinks")
router.register(r"datasourceprobeusers", DataSourceProbeUserViewSet, basename="datasourceprobeusers")
router.register(r"accessrequests", AccessRequestViewSet, basename="accessrequests")
router.register(r"observability/health", DataSourceHealthMetricViewSet, basename="observability-health")
router.register(r"quality/metrics", DataQualityMetricViewSet, basename="quality-metrics")


urlpatterns = [
    path("search/", GlobalSearchAPIView.as_view(), name="global-search"),
    path("organizations/tree/", OrganizationTreeView.as_view(), name="organization-tree"),
    # Auth
    path("auth/me/", MeView.as_view(), name="api-me"),
    path('auth/login/', LoginView.as_view(), name='knox_login'),
    path('auth/logout/', LogoutView.as_view(), name='knox_logout'),
    path('auth/logoutall/', LogoutAllView.as_view(), name='knox_logoutall'),

    # Probe Enrollment & Key Rotation (Fase A Ed25519)
    path('probes/enroll/', ProbeEnrollView.as_view(), name='probe-enroll'),
    path('probes/rotate-key/', ProbeRotateKeyView.as_view(), name='probe-rotate-key'),
    path('probes/keyring/', ProbeKeyringView.as_view(), name='probe-keyring'),
    path('probes/schema-sync/', ProbeSchemaSyncView.as_view(), name='probe-schema-sync'),

    path("", include(router.urls)),
]