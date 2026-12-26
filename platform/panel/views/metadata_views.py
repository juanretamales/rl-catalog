from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from core.models import DataSourceType, Licence, Tag, VisibilityLevel
from core.forms import DataSourceTypeForm, LicenceForm, TagForm, VisibilityLevelForm

# --- DataSourceType ---

@user_passes_test(lambda u: u.is_staff)
def panel_datasourcetypes_view(request):
    items = DataSourceType.objects.all().order_by("name")
    return render(request, "panel/catalog/datasourcetype_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_datasourcetype_create_view(request):
    if request.method == "POST":
        form = DataSourceTypeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tipo de DataSource creado exitosamente.")
            return redirect("panel_datasourcetypes")
    else:
        form = DataSourceTypeForm()
    
    return render(request, "panel/catalog/datasourcetype_form.html", {
        "form": form,
        "title": "Crear Tipo de DataSource"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_datasourcetype_edit_view(request, dst_id):
    dst = get_object_or_404(DataSourceType, id=dst_id)
    if request.method == "POST":
        form = DataSourceTypeForm(request.POST, instance=dst)
        if form.is_valid():
            form.save()
            messages.success(request, "Tipo de DataSource actualizado exitosamente.")
            return redirect("panel_datasourcetypes")
    else:
        form = DataSourceTypeForm(instance=dst)
    
    return render(request, "panel/catalog/datasourcetype_form.html", {
        "form": form,
        "title": "Editar Tipo de DataSource"
    })

# --- Licence ---

@user_passes_test(lambda u: u.is_staff)
def panel_licences_view(request):
    items = Licence.objects.all().order_by("name")
    return render(request, "panel/metadata/licence_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_licence_create_view(request):
    if request.method == "POST":
        form = LicenceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Licencia creada exitosamente.")
            return redirect("panel_licences")
    else:
        form = LicenceForm()
    
    return render(request, "panel/metadata/licence_form.html", {
        "form": form,
        "title": "Crear Licencia"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_licence_edit_view(request, licence_id):
    licence = get_object_or_404(Licence, id=licence_id)
    if request.method == "POST":
        form = LicenceForm(request.POST, instance=licence)
        if form.is_valid():
            form.save()
            messages.success(request, "Licencia actualizada exitosamente.")
            return redirect("panel_licences")
    else:
        form = LicenceForm(instance=licence)
    
    return render(request, "panel/metadata/licence_form.html", {
        "form": form,
        "title": "Editar Licencia"
    })

# --- Tag ---

@user_passes_test(lambda u: u.is_staff)
def panel_tags_view(request):
    items = Tag.objects.exclude(status=Tag.Status.DELETED).order_by("name")
    return render(request, "panel/metadata/tag_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_tag_create_view(request):
    if request.method == "POST":
        form = TagForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Etiqueta (Tag) creada exitosamente.")
            return redirect("panel_tags")
    else:
        form = TagForm()
    
    return render(request, "panel/metadata/tag_form.html", {
        "form": form,
        "title": "Crear Etiqueta"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_tag_edit_view(request, tag_id):
    tag = get_object_or_404(Tag, id=tag_id)
    if request.method == "POST":
        form = TagForm(request.POST, instance=tag)
        if form.is_valid():
            form.save()
            messages.success(request, "Etiqueta (Tag) actualizada exitosamente.")
            return redirect("panel_tags")
    else:
        form = TagForm(instance=tag)
    
    return render(request, "panel/metadata/tag_form.html", {
        "form": form,
        "title": "Editar Etiqueta"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_tag_delete_view(request, tag_id):
    obj = get_object_or_404(Tag, id=tag_id)
    if request.method == "POST":
        obj.status = Tag.Status.DELETED
        obj.save()
        messages.success(request, "Etiqueta eliminada exitosamente.")
    return redirect("panel_tags")

# --- VisibilityLevel ---

@user_passes_test(lambda u: u.is_staff)
def panel_visibilitylevels_view(request):
    items = VisibilityLevel.objects.all().order_by("name")
    return render(request, "panel/access/visibilitylevel_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_visibilitylevel_create_view(request):
    if request.method == "POST":
        form = VisibilityLevelForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Nivel de visibilidad creado exitosamente.")
            return redirect("panel_visibilitylevels")
    else:
        form = VisibilityLevelForm()
    
    return render(request, "panel/access/visibilitylevel_form.html", {
        "form": form,
        "title": "Crear Nivel de Visibilidad"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_visibilitylevel_edit_view(request, vl_id):
    vl = get_object_or_404(VisibilityLevel, id=vl_id)
    if request.method == "POST":
        form = VisibilityLevelForm(request.POST, instance=vl)
        if form.is_valid():
            form.save()
            messages.success(request, "Nivel de visibilidad actualizado exitosamente.")
            return redirect("panel_visibilitylevels")
    else:
        form = VisibilityLevelForm(instance=vl)
    
    return render(request, "panel/access/visibilitylevel_form.html", {
        "form": form,
        "title": "Editar Nivel de Visibilidad"
    })
