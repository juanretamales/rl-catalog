from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from core.models import Organization

@user_passes_test(lambda u: u.is_staff)
def panel_organization_view(request):
    page_number = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))

    search = request.GET.get("search", "").strip()

    orgs_qs = Organization.objects.all().order_by('code')

    if search:
        orgs_qs = orgs_qs.filter(
            Q(code__icontains=search) |
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    paginator = Paginator(orgs_qs, page_size)
    page_orgs = paginator.get_page(page_number)

    context = {
        "organizations": page_orgs,
        "search": search,
        "filter_search": True,
        "filter_page_size": True,
    }

    return render(request, 'panel/organization/organizations.html', context)


@user_passes_test(lambda u: u.is_staff)
def panel_organization_create_view(request):
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        parent_id = request.POST.get('parent', '').strip()
        status = request.POST.get('status', 'ACTIVE').strip()
        
        try:
            level = int(request.POST.get('level', 1))
        except ValueError:
            level = 1

        is_public = request.POST.get('is_public') == 'on'
        try:
            sort_order = int(request.POST.get('sort_order', 0))
        except ValueError:
            sort_order = 0

        errors = []

        if not code:
            errors.append('El código es obligatorio.')

        if not name:
            errors.append('El nombre es obligatorio.')

        if Organization.objects.filter(code=code).exists():
            errors.append('El código ya existe.')

        parent = None
        if parent_id:
            try:
                parent = Organization.objects.get(id=parent_id)
            except Organization.DoesNotExist:
                errors.append('Organización padre no válida.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'panel/organization/organization_form.html', {
                'form_mode': 'create',
                'organizations': Organization.objects.all(),
                'code': code,
                'name': name,
                'description': description,
                'parent_id': parent_id,
            })

        try:
            Organization.objects.create(
                code=code,
                name=name,
                description=description,
                parent=parent,
                status=status,
                level=level,
                is_public=is_public,
                sort_order=sort_order,
            )
            messages.success(request, 'Organización creada correctamente.')
            return redirect('panel_organizations')
        except Exception as e:
            messages.error(request, f'Error al crear la organización: {e}')
            return render(request, 'panel/organization/organization_form.html', {
                'form_mode': 'create',
                'organizations': Organization.objects.all(),
                'code': code,
                'name': name,
                'description': description,
                'parent_id': parent_id,
            })

    return render(request, 'panel/organization/organization_form.html', {'form_mode': 'create', 'organizations': Organization.objects.all()})


@user_passes_test(lambda u: u.is_staff)
def panel_organization_edit_view(request, org_id):
    org = get_object_or_404(Organization, id=org_id)

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', 'ACTIVE').strip()
        
        try:
            level = int(request.POST.get('level', 1))
        except ValueError:
            level = 1

        is_public = request.POST.get('is_public') == 'on'
        try:
            sort_order = int(request.POST.get('sort_order', 0))
        except ValueError:
            sort_order = 0

        parent_id = request.POST.get('parent', '').strip()

        errors = []

        if not code:
            errors.append('El código es obligatorio.')

        if not name:
            errors.append('El nombre es obligatorio.')

        if Organization.objects.filter(code=code).exclude(id=org_id).exists():
            errors.append('El código ya existe.')

        parent = None
        if parent_id:
            try:
                parent = Organization.objects.get(id=parent_id)
            except Organization.DoesNotExist:
                errors.append('Organización padre no válida.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'panel/organization/organization_form.html', {
                'form_mode': 'edit',
                'organization': org,
                'organizations': Organization.objects.all(),
                'code': code,
                'name': name,
                'description': description,
                'parent_id': parent_id,
            })

        try:
            org.code = code
            org.name = name
            org.description = description
            org.status = status
            org.level = level
            org.is_public = is_public
            org.sort_order = sort_order
            org.parent = parent
            org.save()
            messages.success(request, 'Organización actualizada correctamente.')
            return redirect('panel_organizations')
        except Exception as e:
            messages.error(request, f'Error al actualizar la organización: {e}')
            return render(request, 'panel/organization/organization_form.html', {
                'form_mode': 'edit',
                'organization': org,
                'organizations': Organization.objects.all(),
                'code': code,
                'name': name,
                'description': description,
                'parent_id': parent_id,
            })

    return render(request, 'panel/organization/organization_form.html', {
        'form_mode': 'edit',
        'organization': org,
        'organizations': Organization.objects.all(),
    })


@user_passes_test(lambda u: u.is_staff)
def panel_organization_delete_view(request, org_id):
    org = get_object_or_404(Organization, id=org_id)

    if request.method == 'POST':
        try:
            if request.user.is_superuser:
                org.delete()
            else:
                org.status = 'DELETED'
                org.save()
            messages.success(request, 'Organización eliminada correctamente.')
            return redirect('panel_organizations')
        except Exception as e:
            messages.error(request, f'Error al eliminar la organización: {e}')
            return redirect('panel_organizations')

    return render(request, 'panel/organization/organization_confirm_delete.html', {'organization': org})
