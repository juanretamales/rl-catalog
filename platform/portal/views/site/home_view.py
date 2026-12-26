from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.shortcuts import render, redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from core.models import DataSource, DataSourceAttachment, DataSourceOrganization, DataSourceDomain, VisibilityLevel, DataSourceType
from core.models import DataDomain, Organization, User, Artifact
from core.utils import render_markdown_safe, render_markdown_bootstrap
from core.utils.datasource_visibility import filter_visible_datasources

# Create your views here.
def home_view(request):
    puede_subir_dataset = request.user.is_authenticated and request.user.is_staff

    context = {
        "puede_subir_dataset": puede_subir_dataset,
        "data_domains": DataDomain.objects.all(),
        "count_datasets": filter_visible_datasources(DataSource.objects.filter(status=DataSource.Status.PUBLISHED), request.user).count(),
        "count_attachments": DataSourceAttachment.objects.filter(versions__status=DataSourceAttachment.Status.ACTIVE).distinct().count(),
        "count_organizations": Organization.objects.count(),
        "count_artifacts": Artifact.objects.filter(status=Artifact.Status.CREATED).count(),
        "recent_datasources": (
            filter_visible_datasources(
                DataSource.objects.filter(status=DataSource.Status.PUBLISHED)
                .select_related("data_source_type", "visibility_level")
                .prefetch_related("organization_links__organization", "domain_links__domain", "tags")
                .order_by('-created_at'),
                request.user,
            )[:3]
        ),
        "recent_artifacts": Artifact.objects.filter(status=Artifact.Status.CREATED).select_related("owner").order_by('-created_at')[:3],
    }
    return render(request, "portal/site/home/inicio.html", context)