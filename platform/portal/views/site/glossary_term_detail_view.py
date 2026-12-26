from django.shortcuts import get_object_or_404, render

from core.models import Glossary, GlossaryTerm
from core.forms import GlossaryForm, GlossaryTermForm

def glossary_term_detail_view(request, pk):
    term = get_object_or_404(
        GlossaryTerm.objects
        .select_related(
            "glossary",
            "glossary__owner",
            "glossary__visibility_level",
            "parent",
        )
        .prefetch_related(
            "glossary__domains",
            "glossary__organizations",
            "children",
        )
        .exclude(status=GlossaryTerm.Status.DELETED),
        pk=pk,
    )

    glossary = term.glossary

    glossaries = (
        Glossary.objects
        .select_related("owner", "visibility_level")
        .prefetch_related("domains", "organizations")
        .exclude(status=Glossary.Status.DELETED)
        .order_by("name")
    )

    sibling_terms = (
        glossary.terms
        .select_related("parent")
        .exclude(status=GlossaryTerm.Status.DELETED)
        .order_by("name")
    )

    child_terms = (
        term.children
        .exclude(status=GlossaryTerm.Status.DELETED)
        .order_by("name")
    )

    return render(request, "portal/site/knowledge/glossary_term_detail.html", {
        "term": term,
        "glossary": glossary,
        "glossaries": glossaries,
        "terms": sibling_terms,
        "child_terms": child_terms,
    })
