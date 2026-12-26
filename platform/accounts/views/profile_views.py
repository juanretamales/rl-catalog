from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from core.forms import ProfileUpdateForm

@login_required
def profile_view(request):
    return render(request, "accounts/perfil.html")

@login_required
def profile_edit(request):
    if not getattr(settings, 'PORTAL_PROFILE_EDIT_ENABLED', False):
        messages.error(request, "La edición de perfil no está habilitada.")
        return redirect("perfil")

    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil actualizado exitosamente.")
            return redirect("perfil")
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, "accounts/profile_edit.html", {"form": form})
