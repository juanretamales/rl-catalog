from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core.views import (
    DataSourceTypeViewSet,
    DataSourceViewSet,
    GovernanceRoleViewSet,
    DataSourceResponsibilityAssignmentViewSet,
    ContributionRoleViewSet,
    DataSourceContributionViewSet,
    DataSourceAttachmentViewSet,
    ArtifactRoleViewSet,
    ArtifactViewSet,
    DataSourcePermissionGrantViewSet,
    DataSourcePermissionEventViewSet,
    DataSourceRelationViewSet,
    ArtifactRelationViewSet,
    DataSourceFilteredViewSet
)
###
# Se deshabilito por que solo API debe exponer endpoints o nos complicaremos 
# mucho, dejo el archivo a modo de referencia pero no debiesemos usarlo a no 
# ser que se justifique algo extrictamente necesario
###
router = DefaultRouter()
# router.register(r"datasource", DataSourceViewSet)
# router.register(r"filter", DataSourceFilteredViewSet, basename="datasource")
# router.register(r"types", DataSourceTypeViewSet, basename="datasource-types")
# router.register(r"governance-roles", GovernanceRoleViewSet, basename="governance-roles")
# router.register(r"responsibility-assignments", DataSourceResponsibilityAssignmentViewSet, basename="responsibility-assignments")
# router.register(r"contribution-roles", ContributionRoleViewSet, basename="contribution-roles")
# router.register(r"contributions", DataSourceContributionViewSet, basename="contributions")
# router.register(r"attachments", DataSourceAttachmentViewSet, basename="attachments")
# router.register(r"artifact-roles", ArtifactRoleViewSet, basename="artifact-roles")
# router.register(r"artifacts", ArtifactViewSet, basename="artifacts")
# router.register(r"permission-grants", DataSourcePermissionGrantViewSet, basename="permission-grants")
# router.register(r"permission-events", DataSourcePermissionEventViewSet, basename="permission-events")
# router.register(r"relations", DataSourceRelationViewSet, basename="relations")
# router.register(r"artifact-relations", ArtifactRelationViewSet, basename="artifact-relations")



### OLDS
# router.register(r"datasource-access-relations", DataSourceAccessRelationViewSet)
# router.register(r"access-requests", AccessRequestViewSet)
# router.register(r"access-request-comments", AccessRequestCommentViewSet)
# router.register(r"artifacts", ArtifactViewSet)
# router.register(r"datasource-relations", DataSourceRelationViewSet)
# router.register(r"artifact-relations", ArtifactRelationViewSet)
# router.register(r"attachments", AttachmentViewSet)
# router.register(r"audit-logs", AuditLogViewSet)
# router.register("auth/me/", MeView.as_view(), basename="me")


urlpatterns = [
    path("", include(router.urls)),
]

