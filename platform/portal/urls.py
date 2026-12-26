from django.urls import path, include
from django.contrib.auth import views as auth_views
from portal.views import (
    home_view,
    datasource_view,
    datasource_detail_view,
    organizations_view,
    datadomains_view,
    datadomain_details_view,
    organization_details_view,
    glossary_detail_view,
    glossary_term_detail_view,
    site_concepts_view,
    site_datasource_permissions_view,
    site_datasource_governance_view,
    artifacts_view,
    artifact_detail_view,
    site_datasource_attachment_download_canonical,
    site_datasource_attachment_download_friendly,
    site_artifact_attachment_download_canonical,
    site_artifact_attachment_download_friendly,
    site_lineage_global_view,
    star_map_view
)
from portal.views.site.search_views import global_search_view
# PORTAL URLS
urlpatterns = [
    path("", home_view, name="inicio"),
    path("search/", global_search_view, name="global_search"),
    path("datasource/", datasource_view, name="datasource_list"),
    path("datasource/<str:code>", datasource_detail_view, name="datasource_detail"),
    path("datasource/<str:code>/attachments/<str:attachment_code>/<str:version_ref>/download/", site_datasource_attachment_download_canonical, name="site_datasource_attachment_canonical"),
    path("datasource/<str:code>/attachments/<str:attachment_code>/<str:version_ref>/name/<path:attachment_name>", site_datasource_attachment_download_friendly, name="site_datasource_attachment_friendly"),
    path("datasource/<str:code>/governance", site_datasource_governance_view, name="datasource_governance_view"),
    path("datasource/<str:code>/permissions", site_datasource_permissions_view, name="datasource_permissions_view"),
    path("lineage/", site_lineage_global_view, name="lineage_global"),
    path("star-map/", star_map_view, name="star_map"),
    path("artifacts/", artifacts_view, name="artifact_list"),
    path("artifacts/<int:pk>/", artifact_detail_view, name="artifact_detail"),
    path("artifacts/<int:pk>/attachments/<str:attachment_code>/<str:version_ref>/download/", site_artifact_attachment_download_canonical, name="site_artifact_attachment_canonical"),
    path("artifacts/<int:pk>/attachments/<str:attachment_code>/<str:version_ref>/name/<path:attachment_name>", site_artifact_attachment_download_friendly, name="site_artifact_attachment_friendly"),
    path("organizations/", organizations_view, name="organization_list"),
    path("organizations/<str:code>/", organization_details_view, name="organization_details"),
    path("datadomains/", datadomains_view, name="datadomain_list"),
    path("datadomains/<str:code>/", datadomain_details_view, name="datadomain_details"),
    path("login/", auth_views.LoginView.as_view(template_name="portal/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path('panel/', include('panel.urls')),
    path("glossaries/", glossary_detail_view, name="glossary_list"),
    path("glossaries/<int:pk>/", glossary_detail_view, name="glossary_detail"),
    path("glossary-terms/<int:pk>/", glossary_term_detail_view, name="glossary_term_detail"),
    path("conceptos/", site_concepts_view, name="site_concepts"),
]

from django.conf.urls import handler404
from django.shortcuts import render

def custom_404(request, exception):
    return render(request, "404.html", status=404)

handler404 = custom_404