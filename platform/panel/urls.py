from django.urls import path

from panel.views.home_views import panel_home_view
from panel.views.audit_views import (
    panel_audit_access_view,
    panel_audit_permissions_view
)
from panel.views.user_views import (
    panel_user_view,
    panel_user_create_view,
    panel_user_edit_view,
    panel_user_delete_view,
)
from panel.views.organization_views import (
    panel_organization_view,
    panel_organization_create_view,
    panel_organization_edit_view,
    panel_organization_delete_view,
)
from panel.views.datadomain_views import (
    panel_datadomains_view,
    panel_datadomain_create_view,
    panel_datadomain_edit_view,
    panel_datadomain_delete_view,
)
from panel.views.datasource_views import (
    datasource_create_view,
    datasource_edit_view,
    datasource_relations_view,
    panel_datasource_list_view,
    panel_datasource_detail_view,
    panel_datasource_permissions_view,
    panel_datasource_permission_edit_view,
    panel_datasource_governance_view,
    panel_datasource_governance_edit_view,
    panel_datasource_attachments_view,
    panel_datasource_attachment_create_view,
    panel_datasource_attachment_edit_view,
    panel_datasource_attachment_delete_view,
    panel_datasource_attachment_versions_view,
    panel_datasource_attachment_new_version_view,
    panel_datasource_attachment_download_canonical,
    panel_datasource_attachment_download_friendly,
    panel_datasource_attachment_download_legacy,
    panel_datasource_classifications_view,
    panel_datasource_classification_add_view,
    panel_datasource_classification_delete_view,
)
from panel.views.datasource_probe_user_views import panel_datasource_probe_users_view
from panel.views.datasource_structure_views import (
    panel_datasource_structures_view,
    panel_datasource_structure_edit_view,
    panel_datasource_field_edit_view,
)
from panel.views.artifact_views import panel_artifact_list_view
from panel.views.artifact_attachment_views import (
    panel_artifact_attachments_view,
    panel_artifact_attachment_create_view,
    panel_artifact_attachment_edit_view,
    panel_artifact_attachment_delete_view,
    panel_artifact_attachment_versions_view,
    panel_artifact_attachment_new_version_view,
    panel_artifact_attachment_download_canonical,
    panel_artifact_attachment_download_friendly,
    panel_artifact_attachment_download_legacy,
)
from panel.views.glossary_views import (
    panel_glossaries_view,
    panel_glossary_detail_view,
    panel_glossary_create_view,
    panel_glossary_edit_view,
    panel_glossaryterm_create_view,
)
from panel.views.metadata_views import (
    panel_datasourcetypes_view,
    panel_datasourcetype_create_view,
    panel_datasourcetype_edit_view,
    panel_visibilitylevels_view,
    panel_visibilitylevel_create_view,
    panel_visibilitylevel_edit_view,
    panel_tags_view,
    panel_tag_create_view,
    panel_tag_edit_view,
    panel_tag_delete_view,
    panel_licences_view,
    panel_licence_create_view,
    panel_licence_edit_view,
)
from panel.views.role_views import (
    panel_governanceroles_view,
    panel_governancerole_create_view,
    panel_governancerole_edit_view,
    panel_contributionroles_view,
    panel_contributionrole_create_view,
    panel_contributionrole_edit_view,
    panel_artifactroles_view,
    panel_artifactrole_create_view,
    panel_artifactrole_edit_view,
)
from panel.views.classification_views import (
    panel_classifications_view,
    panel_classification_create_view,
    panel_classification_edit_view,
    panel_classification_detail_view,
    panel_classification_delete_view,
    panel_classificationoptions_view,
    panel_classificationoption_create_view,
    panel_classificationoption_edit_view,
    panel_classificationoption_delete_view,
)
from panel.views.probenode_views import (
    panel_probenodes_view,
    panel_probenode_create_view,
    panel_probenode_edit_view,
    panel_probenode_delete_view,
    panel_probenode_health_check_view,
    panel_probenode_explore_view,
    panel_probenode_explore_target_api,
    panel_probenode_import_database_api,
    panel_probenode_generate_enrollment_token_view,
)

from panel.views.panel_lineage_view import (
    panel_lineage_global_view,
    panel_lineage_save_edge_view,
    panel_lineage_delete_edge_view
)
from panel.views.schema_conflicts import (
    conflict_list_view,
    conflict_resolve_view,
)
from panel.views.observability_views import observability_dashboard_view
from panel.views.quality_views import quality_dashboard_view
from panel.views.structure_history import structure_history_view

urlpatterns = [
    path('lineage/', panel_lineage_global_view, name='panel_lineage_global'),
    path('lineage/save-edge/', panel_lineage_save_edge_view, name='panel_lineage_save_edge'),
    path('lineage/delete-edge/', panel_lineage_delete_edge_view, name='panel_lineage_delete_edge'),
    path('datasources/', panel_datasource_list_view, name='panel_datasources'),
    path('datasources/<str:code>/', panel_datasource_detail_view, name='panel_datasource_detail'),
    path('artifacts/', panel_artifact_list_view, name='panel_artifacts'),
    path('artifacts/<int:artifact_id>/attachments', panel_artifact_attachments_view, name='panel_artifact_attachments'),
    path('artifacts/<int:artifact_id>/attachments/create', panel_artifact_attachment_create_view, name='panel_artifact_attachment_create'),
    path('artifacts/<int:artifact_id>/attachments/<int:attachment_id>/edit', panel_artifact_attachment_edit_view, name='panel_artifact_attachment_edit'),
    path('artifacts/<int:artifact_id>/attachments/<int:attachment_id>/delete', panel_artifact_attachment_delete_view, name='panel_artifact_attachment_delete'),
    
    path('artifacts/<int:artifact_id>/attachments/<str:attachment_code>/versions/', panel_artifact_attachment_versions_view, name='panel_artifact_attachment_versions'),
    path('artifacts/<int:artifact_id>/attachments/<str:attachment_code>/new-version/', panel_artifact_attachment_new_version_view, name='panel_artifact_attachment_new_version'),
    
    path('artifacts/<int:artifact_id>/attachments/<str:attachment_code>/<str:version_ref>/download/', panel_artifact_attachment_download_canonical, name='panel_artifact_attachment_canonical'),
    path('artifacts/<int:artifact_id>/attachments/<str:attachment_code>/<str:version_ref>/name/<path:attachment_name>', panel_artifact_attachment_download_friendly, name='panel_artifact_attachment_friendly'),
    path('artifacts/<int:artifact_id>/attachments/<int:attachment_id>/download/', panel_artifact_attachment_download_legacy, name='panel_artifact_attachment_download'),

    path('', panel_home_view, name='panel_home'),
    path('users/', panel_user_view, name='panel_users'),
    path('users/create/', panel_user_create_view, name='panel_user_create'),
    path('users/<int:user_id>/edit/', panel_user_edit_view, name='panel_user_edit'),
    path('users/<int:user_id>/delete/', panel_user_delete_view, name='panel_user_delete'),
    path('organizations/', panel_organization_view, name='panel_organizations'),
    path('organizations/create/', panel_organization_create_view, name='panel_organization_create'),
    path('organizations/<int:org_id>/edit/', panel_organization_edit_view, name='panel_organization_edit'),
    path('organizations/<int:org_id>/delete/', panel_organization_delete_view, name='panel_organization_delete'),
    path('datadomains/', panel_datadomains_view, name='panel_datadomains'),
    path('datadomains/create/', panel_datadomain_create_view, name='panel_datadomain_create'),
    path('datadomains/<int:domain_id>/edit/', panel_datadomain_edit_view, name='panel_datadomain_edit'),
    path('datadomains/<int:domain_id>/delete/', panel_datadomain_delete_view, name='panel_datadomain_delete'),
    path('glossaries/', panel_glossaries_view, name='panel_glossaries'),
    path('glossaries/<int:glossary_id>/', panel_glossary_detail_view, name='panel_glossary_detail'),
    path('glossaries/create/', panel_glossary_create_view, name='panel_glossary_create'),
    path('glossaries/<int:glossary_id>/edit/', panel_glossary_edit_view, name='panel_glossary_edit'),
    path('glossaries/<int:glossary_id>/terms/create/', panel_glossaryterm_create_view, name='panel_glossaryterm_create'),
    path('datasourcetypes/', panel_datasourcetypes_view, name='panel_datasourcetypes'),
    path('datasourcetypes/create/', panel_datasourcetype_create_view, name='panel_datasourcetype_create'),
    path('datasourcetypes/<int:dst_id>/edit/', panel_datasourcetype_edit_view, name='panel_datasourcetype_edit'),
    path('visibilitylevels/', panel_visibilitylevels_view, name='panel_visibilitylevels'),
    path('visibilitylevels/create/', panel_visibilitylevel_create_view, name='panel_visibilitylevel_create'),
    path('visibilitylevels/<int:vl_id>/edit/', panel_visibilitylevel_edit_view, name='panel_visibilitylevel_edit'),
    path('governanceroles/', panel_governanceroles_view, name='panel_governanceroles'),
    path('governanceroles/create/', panel_governancerole_create_view, name='panel_governancerole_create'),
    path('governanceroles/<int:role_id>/edit/', panel_governancerole_edit_view, name='panel_governancerole_edit'),
    path('contributionroles/', panel_contributionroles_view, name='panel_contributionroles'),
    path('contributionroles/create/', panel_contributionrole_create_view, name='panel_contributionrole_create'),
    path('contributionroles/<int:role_id>/edit/', panel_contributionrole_edit_view, name='panel_contributionrole_edit'),
    path('artifactroles/', panel_artifactroles_view, name='panel_artifactroles'),
    path('artifactroles/create/', panel_artifactrole_create_view, name='panel_artifactrole_create'),
    path('artifactroles/<int:role_id>/edit/', panel_artifactrole_edit_view, name='panel_artifactrole_edit'),
    path('tags/', panel_tags_view, name='panel_tags'),
    path('tags/create/', panel_tag_create_view, name='panel_tag_create'),
    path('tags/<int:tag_id>/edit/', panel_tag_edit_view, name='panel_tag_edit'),
    path('tags/<int:tag_id>/delete/', panel_tag_delete_view, name='panel_tag_delete'),
    path('licences/', panel_licences_view, name='panel_licences'),
    path('licences/create/', panel_licence_create_view, name='panel_licence_create'),
    path('licences/<int:licence_id>/edit/', panel_licence_edit_view, name='panel_licence_edit'),
    path('classifications/', panel_classifications_view, name='panel_classifications'),
    path('classifications/<int:classification_id>/', panel_classification_detail_view, name='panel_classification_detail'),
    path('classifications/create/', panel_classification_create_view, name='panel_classification_create'),
    path('classifications/<int:classification_id>/edit/', panel_classification_edit_view, name='panel_classification_edit'),
    path('classifications/<int:classification_id>/delete/', panel_classification_delete_view, name='panel_classification_delete'),
    path('classifications/<int:classification_id>/options/create/', panel_classificationoption_create_view, name='panel_classificationoption_create'),
    # Deprecated path left for compatibility temporarily
    # path('classificationoptions/', panel_classificationoptions_view, name='panel_classificationoptions'),
    # path('classificationoptions/create/', panel_classificationoption_create_view, name='panel_classificationoption_create'),
    path('classifications/options/<int:option_id>/edit/', panel_classificationoption_edit_view, name='panel_classificationoption_edit'),
    path('classifications/options/<int:option_id>/delete/', panel_classificationoption_delete_view, name='panel_classificationoption_delete'),
    path('audit/access/', panel_audit_access_view, name='panel_audit_access'),
    path('audit/permissions/', panel_audit_permissions_view, name='panel_audit_permissions'),
    path('datasource/<str:code>/edit', datasource_edit_view, name='panel_datasource_edit'),
    path('datasource/<str:code>/governance', panel_datasource_governance_view, name='panel_datasource_governance'),
    path('datasource/<str:code>/governance/<int:assignment_id>/edit', panel_datasource_governance_edit_view, name='panel_datasource_governance_edit'),
    path('datasource/<str:code>/relations', datasource_relations_view, name='panel_datasource_relations'),
    path('datasource/<str:code>/permissions', panel_datasource_permissions_view, name='panel_datasource_permissions'),
    path('datasource/<str:code>/permissions/<int:grant_id>/edit', panel_datasource_permission_edit_view, name='panel_datasource_permission_edit'),
    path('datasource/<str:code>/classifications', panel_datasource_classifications_view, name='panel_datasource_classifications'),
    path('datasource/<str:code>/classifications/add', panel_datasource_classification_add_view, name='panel_datasource_classification_add'),
    path('datasource/<str:code>/classifications/<int:assignment_id>/delete', panel_datasource_classification_delete_view, name='panel_datasource_classification_delete'),
    path('datasource/<str:code>/probe-users/', panel_datasource_probe_users_view, name='panel_datasource_probe_users'),
    path('datasource/<str:code>/structures/', panel_datasource_structures_view, name='panel_datasource_structures'),
    path('datasource/<str:code>/structures/<int:structure_id>/edit/', panel_datasource_structure_edit_view, name='panel_datasource_structure_edit'),
    path('datasource/<str:code>/fields/<int:field_id>/edit/', panel_datasource_field_edit_view, name='panel_datasource_field_edit'),
    path('datasource/<str:datasource_code>/attachments', panel_datasource_attachments_view, name='panel_datasource_attachments'),
    path('datasource/<str:datasource_code>/attachments/create', panel_datasource_attachment_create_view, name='panel_datasource_attachment_create'),
    path('datasource/<str:datasource_code>/attachments/<int:attachment_id>/edit', panel_datasource_attachment_edit_view, name='panel_datasource_attachment_edit'),
    path('datasource/<str:datasource_code>/attachments/<int:attachment_id>/delete', panel_datasource_attachment_delete_view, name='panel_datasource_attachment_delete'),
    
    # Versiones
    path('datasource/<str:datasource_code>/attachments/<str:attachment_code>/versions/', panel_datasource_attachment_versions_view, name='panel_datasource_attachment_versions'),
    path('datasource/<str:datasource_code>/attachments/<str:attachment_code>/new-version/', panel_datasource_attachment_new_version_view, name='panel_datasource_attachment_new_version'),
    
    # Descarga Canonical y Friendly
    path('datasource/<str:datasource_code>/attachments/<str:attachment_code>/<str:version_ref>/download/', panel_datasource_attachment_download_canonical, name='panel_datasource_attachment_canonical'),
    path('datasource/<str:datasource_code>/attachments/<str:attachment_code>/<str:version_ref>/name/<path:attachment_name>', panel_datasource_attachment_download_friendly, name='panel_datasource_attachment_friendly'),
    
    
    # Descarga Legacy
    path('datasource/<str:datasource_code>/attachments/<int:attachment_id>/download/', panel_datasource_attachment_download_legacy, name='panel_datasource_attachment_download'),
    
    path('datasource/create/', datasource_create_view, name='panel_datasource_create'),

    # RL Probe Nodes
    path('probenodes/', panel_probenodes_view, name='panel_probenodes'),
    path('probenodes/enrollment-token/', panel_probenode_generate_enrollment_token_view, name='panel_probenode_enrollment_token'),
    path('probenodes/create/', panel_probenode_create_view, name='panel_probenode_create'),
    path('probenodes/<int:node_id>/edit/', panel_probenode_edit_view, name='panel_probenode_edit'),
    path('probenodes/<int:node_id>/delete/', panel_probenode_delete_view, name='panel_probenode_delete'),
    path('probenodes/<int:node_id>/health/', panel_probenode_health_check_view, name='panel_probenode_health_check'),
    path('probenodes/<int:node_id>/explore/', panel_probenode_explore_view, name='panel_probenode_explore'),
    path('probenodes/<int:node_id>/explore/target/<str:target_name>/', panel_probenode_explore_target_api, name='panel_probenode_explore_target_api'),
    path('probenodes/<int:node_id>/explore/target/<str:target_name>/import/', panel_probenode_import_database_api, name='panel_probenode_import_database_api'),

    # Schema Conflict Resolution Center & Structure Time Machine
    path('conflicts/', conflict_list_view, name='panel_schema_conflicts'),
    path('conflicts/<int:pk>/resolve/', conflict_resolve_view, name='panel_schema_conflict_resolve'),
    path('structures/<int:pk>/history/', structure_history_view, name='panel_structure_history'),

    # Observability
    path('observability/', observability_dashboard_view, name='panel_observability'),
    path('quality/', quality_dashboard_view, name='panel_quality'),
]