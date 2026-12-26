import json
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from core.models import User
from core.utils.panel_permissions import can_access_panel


def panel_user_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')
    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    search = request.GET.get("search", "").strip()
    is_active_filter = request.GET.get("is_active", "").strip()
    organization_filter = request.GET.get("organization", "").strip()
    is_external_filter = request.GET.get("is_external", "").strip()
    login_habilitado_filter = request.GET.get("login_habilitado", "").strip()

    users_qs = User.objects.all().order_by('username')

    if search:
        users_qs = users_qs.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(second_name__icontains=search) |
            Q(father_lastname__icontains=search) |
            Q(mother_lastname__icontains=search) |
            Q(email__icontains=search) |
            Q(organization__icontains=search)
        )

    if is_active_filter:
        if is_active_filter == 'true':
            users_qs = users_qs.filter(is_active=True)
        elif is_active_filter == 'false':
            users_qs = users_qs.filter(is_active=False)

    if organization_filter:
        users_qs = users_qs.filter(organization__icontains=organization_filter)

    if is_external_filter:
        if is_external_filter == 'true':
            users_qs = users_qs.filter(is_external=True)
        elif is_external_filter == 'false':
            users_qs = users_qs.filter(is_external=False)

    if login_habilitado_filter:
        if login_habilitado_filter == 'true':
            users_qs = users_qs.filter(login_habilitado=True)
        elif login_habilitado_filter == 'false':
            users_qs = users_qs.filter(login_habilitado=False)

    paginator = Paginator(users_qs, page_size)
    page_users = paginator.get_page(page_number)

    context = {
        "users": page_users,
        "search": search,
        "is_active_filter": is_active_filter,
        "organization_filter": organization_filter,
        "is_external_filter": is_external_filter,
        "login_habilitado_filter": login_habilitado_filter,
        "filter_search": True,
        "filter_is_active": True,
        "filter_organization": True,
        "filter_is_external": True,
        "filter_login_habilitado": True,
        "filter_page_size": True,
    }

    return render(request, 'panel/organization/users.html', context)


def panel_user_create_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        second_name = request.POST.get('second_name', '').strip()
        father_lastname = request.POST.get('father_lastname', '').strip()
        mother_lastname = request.POST.get('mother_lastname', '').strip()
        email = request.POST.get('email', '').strip()
        is_active = request.POST.get('is_active') == 'on'
        is_external = request.POST.get('is_external') == 'on'
        login_habilitado = request.POST.get('login_habilitado') == 'on'
        password = request.POST.get('password', '').strip()
        organization = request.POST.get('organization', '').strip()
        observations = request.POST.get('observations', '').strip()
        metadata_str = request.POST.get('metadata', '').strip()

        errors = []

        if not username:
            errors.append('El username es obligatorio.')

        if User.objects.filter(username=username).exists():
            errors.append('El username ya existe.')

        if login_habilitado and not password:
            errors.append('La contraseña es obligatoria si el login está habilitado.')

        metadata = None
        if metadata_str:
            try:
                metadata = json.loads(metadata_str)
            except json.JSONDecodeError:
                errors.append('Los metadatos deben ser un JSON válido.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'panel/organization/user_form.html', {
                'form_mode': 'create',
                'selected_user': None,
                'username': username,
                'first_name': first_name,
                'second_name': second_name,
                'father_lastname': father_lastname,
                'mother_lastname': mother_lastname,
                'email': email,
                'is_active': is_active,
                'is_external': is_external,
                'login_habilitado': login_habilitado,
                'organization': organization,
                'observations': observations,
                'metadata': metadata_str,
            })

        try:
            user = User.objects.create(
                username=username,
                first_name=first_name,
                second_name=second_name,
                father_lastname=father_lastname,
                mother_lastname=mother_lastname,
                email=email,
                is_active=is_active,
                is_external=is_external,
                login_habilitado=login_habilitado,
                organization=organization,
                observations=observations,
                metadata=metadata,
            )
            if login_habilitado and password:
                user.set_password(password)
                user.save()
            messages.success(request, 'Usuario creado correctamente.')
            return redirect('panel_users')
        except Exception as e:
            messages.error(request, f'Error al crear el usuario: {e}')
            return render(request, 'panel/organization/user_form.html', {
                'form_mode': 'create',
                'selected_user': None,
                'username': username,
                'first_name': first_name,
                'second_name': second_name,
                'father_lastname': father_lastname,
                'mother_lastname': mother_lastname,
                'email': email,
                'is_active': is_active,
                'is_external': is_external,
                'login_habilitado': login_habilitado,
                'organization': organization,
                'observations': observations,
                'metadata': metadata_str,
            })

    return render(request, 'panel/organization/user_form.html', {'form_mode': 'create', 'selected_user': None})


def panel_user_edit_view(request, user_id):
    if not can_access_panel(request.user):
        return redirect('inicio')
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        second_name = request.POST.get('second_name', '').strip()
        father_lastname = request.POST.get('father_lastname', '').strip()
        mother_lastname = request.POST.get('mother_lastname', '').strip()
        email = request.POST.get('email', '').strip()
        is_active = request.POST.get('is_active') == 'on'
        is_external = request.POST.get('is_external') == 'on'
        login_habilitado = request.POST.get('login_habilitado') == 'on'
        password = request.POST.get('password', '').strip()
        organization = request.POST.get('organization', '').strip()
        observations = request.POST.get('observations', '').strip()
        metadata_str = request.POST.get('metadata', '').strip()

        errors = []

        if not username:
            errors.append('El username es obligatorio.')

        if User.objects.filter(username=username).exclude(id=user_id).exists():
            errors.append('El username ya existe.')

        if login_habilitado and not password and not user.has_usable_password():
            errors.append('La contraseña es obligatoria si el login está habilitado y no tiene una contraseña existente.')

        metadata = None
        if metadata_str:
            try:
                metadata = json.loads(metadata_str)
            except json.JSONDecodeError:
                errors.append('Los metadatos deben ser un JSON válido.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'panel/organization/user_form.html', {
                'form_mode': 'edit',
                'selected_user': user,
                'username': username,
                'first_name': first_name,
                'second_name': second_name,
                'father_lastname': father_lastname,
                'mother_lastname': mother_lastname,
                'email': email,
                'is_active': is_active,
                'is_external': is_external,
                'login_habilitado': login_habilitado,
                'organization': organization,
                'observations': observations,
                'metadata': metadata_str,
            })

        try:
            user.username = username
            user.first_name = first_name
            user.second_name = second_name
            user.father_lastname = father_lastname
            user.mother_lastname = mother_lastname
            user.email = email
            user.is_active = is_active
            user.is_external = is_external
            user.login_habilitado = login_habilitado
            user.organization = organization
            user.observations = observations
            user.metadata = metadata
            if login_habilitado and password:
                user.set_password(password)
            user.save()
            messages.success(request, 'Usuario actualizado correctamente.')
            return redirect('panel_users')
        except Exception as e:
            messages.error(request, f'Error al actualizar el usuario: {e}')
            return render(request, 'panel/organization/user_form.html', {
                'form_mode': 'edit',
                'selected_user': user,
                'username': username,
                'first_name': first_name,
                'second_name': second_name,
                'father_lastname': father_lastname,
                'mother_lastname': mother_lastname,
                'email': email,
                'is_active': is_active,
                'is_external': is_external,
                'login_habilitado': login_habilitado,
                'organization': organization,
                'observations': observations,
                'metadata': metadata_str,
            })

    return render(request, 'panel/organization/user_form.html', {
        'form_mode': 'edit',
        'selected_user': user,
    })


def panel_user_delete_view(request, user_id):
    if not can_access_panel(request.user):
        return redirect('inicio')
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        try:
            user.delete()
            messages.success(request, 'Usuario eliminado correctamente.')
            return redirect('panel_users')
        except Exception as e:
            messages.error(request, f'Error al eliminar el usuario: {e}')
            return redirect('panel_users')

    return render(request, 'panel/organization/user_confirm_delete.html', {'selected_user': user})
