from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from core.models import GovernanceRole, ContributionRole, ArtifactRole
from core.forms import GovernanceRoleForm, ContributionRoleForm, ArtifactRoleForm

# --- GovernanceRole ---

@user_passes_test(lambda u: u.is_staff)
def panel_governanceroles_view(request):
    items = GovernanceRole.objects.all().order_by("name")
    return render(request, "panel/organization/governancerole_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_governancerole_create_view(request):
    if request.method == "POST":
        form = GovernanceRoleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Rol de Gobernanza creado exitosamente.")
            return redirect("panel_governanceroles")
    else:
        form = GovernanceRoleForm()
    
    return render(request, "panel/organization/governancerole_form.html", {
        "form": form,
        "title": "Crear Rol de Gobernanza"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_governancerole_edit_view(request, role_id):
    role = get_object_or_404(GovernanceRole, id=role_id)
    if request.method == "POST":
        form = GovernanceRoleForm(request.POST, instance=role)
        if form.is_valid():
            form.save()
            messages.success(request, "Rol de Gobernanza actualizado exitosamente.")
            return redirect("panel_governanceroles")
    else:
        form = GovernanceRoleForm(instance=role)
    
    return render(request, "panel/organization/governancerole_form.html", {
        "form": form,
        "title": "Editar Rol de Gobernanza"
    })

# --- ContributionRole ---

@user_passes_test(lambda u: u.is_staff)
def panel_contributionroles_view(request):
    items = ContributionRole.objects.all().order_by("name")
    return render(request, "panel/organization/contributionrole_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_contributionrole_create_view(request):
    if request.method == "POST":
        form = ContributionRoleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Rol de Contribución creado exitosamente.")
            return redirect("panel_contributionroles")
    else:
        form = ContributionRoleForm()
    
    return render(request, "panel/organization/contributionrole_form.html", {
        "form": form,
        "title": "Crear Rol de Contribución"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_contributionrole_edit_view(request, role_id):
    role = get_object_or_404(ContributionRole, id=role_id)
    if request.method == "POST":
        form = ContributionRoleForm(request.POST, instance=role)
        if form.is_valid():
            form.save()
            messages.success(request, "Rol de Contribución actualizado exitosamente.")
            return redirect("panel_contributionroles")
    else:
        form = ContributionRoleForm(instance=role)
    
    return render(request, "panel/organization/contributionrole_form.html", {
        "form": form,
        "title": "Editar Rol de Contribución"
    })

# --- ArtifactRole ---

@user_passes_test(lambda u: u.is_staff)
def panel_artifactroles_view(request):
    items = ArtifactRole.objects.all().order_by("name")
    return render(request, "panel/organization/artifactrole_list.html", {"items": items})

@user_passes_test(lambda u: u.is_staff)
def panel_artifactrole_create_view(request):
    if request.method == "POST":
        form = ArtifactRoleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Rol de Artefacto creado exitosamente.")
            return redirect("panel_artifactroles")
    else:
        form = ArtifactRoleForm()
    
    return render(request, "panel/organization/artifactrole_form.html", {
        "form": form,
        "title": "Crear Rol de Artefacto"
    })

@user_passes_test(lambda u: u.is_staff)
def panel_artifactrole_edit_view(request, role_id):
    role = get_object_or_404(ArtifactRole, id=role_id)
    if request.method == "POST":
        form = ArtifactRoleForm(request.POST, instance=role)
        if form.is_valid():
            form.save()
            messages.success(request, "Rol de Artefacto actualizado exitosamente.")
            return redirect("panel_artifactroles")
    else:
        form = ArtifactRoleForm(instance=role)
    
    return render(request, "panel/organization/artifactrole_form.html", {
        "form": form,
        "title": "Editar Rol de Artefacto"
    })
