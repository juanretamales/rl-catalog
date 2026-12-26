from django.shortcuts import render
from django.views.decorators.http import require_GET

@require_GET
def site_concepts_view(request):
    """
    Renderiza la guía rápida de onboarding con los conceptos principales de RL Catalog.
    """
    return render(request, "portal/site/knowledge/concepts.html")
