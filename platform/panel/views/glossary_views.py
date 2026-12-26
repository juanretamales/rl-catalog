from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from core.models import Glossary, GlossaryTerm
from core.forms import GlossaryForm, GlossaryTermForm

@user_passes_test(lambda u: u.is_staff)
def panel_glossary_create_view(request):
    if request.method == "POST":
        form = GlossaryForm(request.POST)
        if form.is_valid():
            glossary = form.save()
            messages.success(request, "Glosario creado exitosamente.")
            return redirect("panel_glossaries")
    else:
        form = GlossaryForm()
    
    return render(request, "panel/knowledge/glossary_form.html", {
        "form": form,
        "title": "Crear Glosario"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_glossary_edit_view(request, glossary_id):
    glossary = get_object_or_404(Glossary, id=glossary_id)
    if request.method == "POST":
        form = GlossaryForm(request.POST, instance=glossary)
        if form.is_valid():
            form.save()
            messages.success(request, "Glosario actualizado exitosamente.")
            return redirect("panel_glossary_detail", glossary_id=glossary.id)
    else:
        form = GlossaryForm(instance=glossary)
    
    return render(request, "panel/knowledge/glossary_form.html", {
        "form": form,
        "title": "Editar Glosario",
        "glossary": glossary
    })

@user_passes_test(lambda u: u.is_staff)
def panel_glossaryterm_create_view(request, glossary_id):
    glossary = get_object_or_404(Glossary, id=glossary_id)
    if request.method == "POST":
        form = GlossaryTermForm(request.POST, glossary=glossary)
        if form.is_valid():
            term = form.save(commit=False)
            term.glossary = glossary
            term.save()
            messages.success(request, "Término creado exitosamente.")
            return redirect("panel_glossary_detail", glossary_id=glossary.id)
    else:
        form = GlossaryTermForm(glossary=glossary)
    
    return render(request, "panel/knowledge/glossaryterm_form.html", {
        "form": form,
        "glossary": glossary,
        "title": f"Crear Término para {glossary.name}"
    })


@user_passes_test(lambda u: u.is_staff)
def panel_glossaries_view(request):
    glossaries = Glossary.objects.exclude(status=Glossary.Status.DELETED).order_by("name")
    return render(request, "panel/knowledge/glossary_list.html", {"glossaries": glossaries})


@user_passes_test(lambda u: u.is_staff)
def panel_glossary_detail_view(request, glossary_id):
    glossary = get_object_or_404(Glossary, id=glossary_id)
    terms = glossary.terms.exclude(status=GlossaryTerm.Status.DELETED).select_related("parent").order_by("name")
    
    return render(request, "panel/knowledge/glossary_detail.html", {
        "glossary": glossary,
        "terms": terms
    })
