from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from core.models import Classification, ClassificationOption
from core.forms import ClassificationForm, ClassificationOptionForm

# --- Classification ---

@user_passes_test(lambda u: u.is_staff)
def panel_classifications_view(request):
    items = Classification.objects.exclude(status=Classification.Status.DELETED).order_by("sort_order", "name")
    return render(request, "panel/metadata/classification_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_classification_create_view(request):
    if request.method == "POST":
        form = ClassificationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Clasificación creada exitosamente.")
            return redirect("panel_classifications")
    else:
        form = ClassificationForm()
    
    return render(request, "panel/metadata/classification_form.html", {
        "form": form,
        "title": "Crear Clasificación"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_classification_edit_view(request, classification_id):
    obj = get_object_or_404(Classification, id=classification_id)
    if request.method == "POST":
        form = ClassificationForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Clasificación actualizada exitosamente.")
            return redirect("panel_classifications")
    else:
        form = ClassificationForm(instance=obj)
    
    return render(request, "panel/metadata/classification_form.html", {
        "form": form,
        "title": "Editar Clasificación"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_classification_delete_view(request, classification_id):
    obj = get_object_or_404(Classification, id=classification_id)
    if request.method == "POST":
        obj.status = Classification.Status.DELETED
        obj.save()
        messages.success(request, "Clasificación eliminada exitosamente.")
    return redirect("panel_classifications")

# --- Classification Detail ---

@user_passes_test(lambda u: u.is_staff)
def panel_classification_detail_view(request, classification_id):
    classification = get_object_or_404(Classification, id=classification_id)
    options = classification.options.exclude(status=ClassificationOption.Status.DELETED).order_by("sort_order", "name")
    
    return render(request, "panel/metadata/classification_detail.html", {
        "classification": classification,
        "options": options
    })

# --- ClassificationOption ---

@user_passes_test(lambda u: u.is_staff)
def panel_classificationoptions_view(request):
    # Deprecated
    items = ClassificationOption.objects.all().select_related("classification").order_by("classification__sort_order", "sort_order", "name")
    return render(request, "panel/metadata/classificationoption_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_classificationoption_create_view(request, classification_id=None):
    classification = get_object_or_404(Classification, id=classification_id) if classification_id else None
    
    if request.method == "POST":
        form = ClassificationOptionForm(request.POST, classification=classification)
        if form.is_valid():
            option = form.save(commit=False)
            if classification:
                option.classification = classification
            option.save()
            messages.success(request, "Opción creada exitosamente.")
            if classification:
                return redirect("panel_classification_detail", classification_id=classification.id)
            return redirect("panel_classifications")
    else:
        form = ClassificationOptionForm(classification=classification)
    
    return render(request, "panel/metadata/classificationoption_form.html", {
        "form": form,
        "classification": classification,
        "title": f"Crear Opción para {classification.name}" if classification else "Crear Opción"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_classificationoption_edit_view(request, option_id):
    obj = get_object_or_404(ClassificationOption, id=option_id)
    if request.method == "POST":
        form = ClassificationOptionForm(request.POST, instance=obj, classification=obj.classification)
        if form.is_valid():
            form.save()
            messages.success(request, "Opción actualizada exitosamente.")
            return redirect("panel_classification_detail", classification_id=obj.classification.id)
    else:
        form = ClassificationOptionForm(instance=obj, classification=obj.classification)
    
    return render(request, "panel/metadata/classificationoption_form.html", {
        "form": form,
        "classification": obj.classification,
        "title": "Editar Opción de Clasificación"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_classificationoption_delete_view(request, option_id):
    obj = get_object_or_404(ClassificationOption, id=option_id)
    classification_id = obj.classification.id
    if request.method == "POST":
        obj.status = ClassificationOption.Status.DELETED
        obj.save()
        messages.success(request, "Opción eliminada exitosamente.")
    return redirect("panel_classification_detail", classification_id=classification_id)
