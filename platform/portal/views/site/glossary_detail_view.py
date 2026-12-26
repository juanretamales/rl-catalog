from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.forms import GlossaryForm, GlossaryTermForm
from core.models import Glossary, GlossaryTerm


def glossary_detail_view(request, pk=None):
    glossaries = (
        Glossary.objects
        .select_related("owner", "visibility_level")
        .prefetch_related("domains", "organizations")
        .exclude(status=Glossary.Status.DELETED)
        .order_by("name")
    )

    if not glossaries.exists():
        return render(request, "portal/site/knowledge/glossary_detail.html", {
            "glossary": None,
            "glossaries": [],
            "terms": [],
        })

    if pk is None:
        glossary = glossaries.first()
    else:
        glossary = get_object_or_404(glossaries, pk=pk)

    terms = (
        glossary.terms
        .select_related("parent")
        .exclude(status=GlossaryTerm.Status.DELETED)
        .order_by("name")
    )

    q = request.GET.get("q")
    status = request.GET.get("status")

    if q:
        terms = terms.filter(
            Q(name__icontains=q)
            | Q(code__icontains=q)
            | Q(definition__icontains=q)
        )

    if status:
        terms = terms.filter(status=status)

    return render(request, "portal/site/knowledge/glossary_detail.html", {
        "glossary": glossary,
        "glossaries": glossaries,
        "terms": terms,
    })

