from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.core.paginator import Paginator
from django.urls import reverse
from django.contrib import messages
from django.db import transaction
from core.models import DataDomain
from core.utils.panel_permissions import can_access_panel
import json

def panel_datadomains_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')
    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    search = request.GET.get("search", "").strip()

    domains_qs = DataDomain.objects.all().order_by('code')

    if search:
        domains_qs = domains_qs.filter(
            Q(code__icontains=search) |
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    paginator = Paginator(domains_qs, page_size)
    page_domains = paginator.get_page(page_number)

    context = {
        "datadomains": page_domains,
        "search": search,
        "filter_search": True,
        "filter_page_size": True,
    }

    return render(request, 'panel/knowledge/datadomains.html', context)


def panel_datadomain_create_view(request):
    if not can_access_panel(request.user):
        return redirect('inicio')
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', 'ACTIVE').strip()
        icon = request.POST.get('icon', '').strip()
        parent_id = request.POST.get('parent', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        try:
            sort_order = int(request.POST.get('sort_order', 0))
        except ValueError:
            sort_order = 0

        parent = None
        if parent_id:
            try:
                parent = DataDomain.objects.get(id=parent_id)
            except DataDomain.DoesNotExist:
                pass

        errors = []

        if not code:
            errors.append('El código es obligatorio.')

        if not name:
            errors.append('El nombre es obligatorio.')

        if DataDomain.objects.filter(code=code).exists():
            errors.append('El código ya existe.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'panel/knowledge/datadomain_form.html', {
                'form_mode': 'create',
                'code': code,
                'name': name,
                'description': description,
            })

        try:
            DataDomain.objects.create(
                code=code,
                name=name,
                description=description,
                status=status,
                icon=icon,
                parent=parent,
                is_public=is_public,
                sort_order=sort_order,
            )
            messages.success(request, 'Dominio de datos creado correctamente.')
            return redirect('panel_datadomains')
        except Exception as e:
            messages.error(request, f'Error al crear el dominio de datos: {e}')
            return render(request, 'panel/knowledge/datadomain_form.html', {
                'form_mode': 'create',
                'code': code,
                'name': name,
                'description': description,
            })

    return render(request, 'panel/knowledge/datadomain_form.html', {'form_mode': 'create'})


def panel_datadomain_edit_view(request, domain_id):
    if not can_access_panel(request.user):
        return redirect('inicio')
    domain = get_object_or_404(DataDomain, id=domain_id)

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', 'ACTIVE').strip()
        icon = request.POST.get('icon', '').strip()
        parent_id = request.POST.get('parent', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        try:
            sort_order = int(request.POST.get('sort_order', 0))
        except ValueError:
            sort_order = 0

        parent = None
        if parent_id:
            try:
                parent = DataDomain.objects.get(id=parent_id)
            except DataDomain.DoesNotExist:
                pass

        errors = []

        if not code:
            errors.append('El código es obligatorio.')

        if not name:
            errors.append('El nombre es obligatorio.')

        if DataDomain.objects.filter(code=code).exclude(id=domain_id).exists():
            errors.append('El código ya existe.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'panel/knowledge/datadomain_form.html', {
                'form_mode': 'edit',
                'datadomain': domain,
                'code': code,
                'name': name,
                'description': description,
            })

        try:
            domain.code = code
            domain.name = name
            domain.description = description
            domain.status = status
            domain.icon = icon
            domain.parent = parent
            domain.is_public = is_public
            domain.sort_order = sort_order
            domain.save()

            messages.success(request, 'Dominio de datos actualizado correctamente.')
            return redirect('panel_datadomains')
        except Exception as e:
            messages.error(request, f'Error al actualizar el dominio de datos: {e}')
            return render(request, 'panel/knowledge/datadomain_form.html', {
                'form_mode': 'edit',
                'datadomain': domain,
                'code': code,
                'name': name,
                'description': description,
            })

    return render(request, 'panel/knowledge/datadomain_form.html', {
        'form_mode': 'edit',
        'datadomain': domain,
    })


def panel_datadomain_delete_view(request, domain_id):
    if not can_access_panel(request.user):
        return redirect('inicio')
    domain = get_object_or_404(DataDomain, id=domain_id)

    if request.method == 'POST':
        try:
            if request.user.is_superuser:
                domain.delete()
            else:
                domain.status = 'DELETED'
                domain.save()
            messages.success(request, 'Dominio de datos eliminado correctamente.')
            return redirect('panel_datadomains')
        except Exception as e:
            messages.error(request, f'Error al eliminar el dominio de datos: {e}')
            return redirect('panel_datadomains')

    return render(request, 'panel/knowledge/datadomain_confirm_delete.html', {'datadomain': domain})
