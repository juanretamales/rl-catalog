from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import DataSource
from .models import AccessRequest
from .forms import AccessRequestForm, AccessRequestReviewForm
from .services.access_request_service import approve_access_request, reject_access_request, is_valid_reviewer
from django.db.models import Q

@login_required
def request_list_view(request):
    my_requests = AccessRequest.objects.filter(Q(requester=request.user) | Q(target_user=request.user)).order_by('-created_at')
    
    from core.models import DataSourceResponsibilityAssignment
    from django.utils import timezone
    now = timezone.now()
    my_ds_ids = DataSourceResponsibilityAssignment.objects.filter(
        user=request.user,
        role__code__in=['DATA_OWNER', 'DATA_STEWARD'],
        revoked_at__isnull=True,
        valid_from__lte=now
    ).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=now)
    ).values_list('datasource_id', flat=True)

    pending_reviews = AccessRequest.objects.filter(
        datasource_id__in=my_ds_ids,
        status=AccessRequest.Status.REQUESTED
    ).order_by('-created_at')

    return render(request, 'portal/servicedesk/request_list.html', {
        'my_requests': my_requests,
        'pending_reviews': pending_reviews
    })

@login_required
def request_create_view(request):
    code = request.GET.get('datasource')
    datasource = get_object_or_404(DataSource, code=code) if code else None
    
    if request.method == 'POST':
        form = AccessRequestForm(request.POST, datasource=datasource)
        if form.is_valid():
            acc_req = form.save(commit=False)
            acc_req.requester = request.user
            acc_req.target_user = request.user
            acc_req.status = AccessRequest.Status.REQUESTED
            acc_req.save()
            messages.success(request, "Solicitud de acceso enviada correctamente.")
            return redirect('servicedesk:request_list')
    else:
        form = AccessRequestForm(datasource=datasource)
        
    return render(request, 'portal/servicedesk/request_form.html', {
        'form': form,
        'datasource': datasource
    })

@login_required
def request_detail_view(request, pk):
    acc_req = get_object_or_404(AccessRequest, pk=pk)
    
    can_review = is_valid_reviewer(request.user, acc_req.datasource) and acc_req.status == AccessRequest.Status.REQUESTED
    
    if request.method == 'POST':
        if not can_review:
            messages.error(request, "No tienes permisos para revisar esta solicitud.")
            return redirect('servicedesk:request_detail', pk=pk)
            
        form = AccessRequestReviewForm(request.POST, instance=acc_req)
        if form.is_valid():
            action = form.cleaned_data['action']
            comment = form.cleaned_data['review_comment']
            provisioned_account = form.cleaned_data.get('provisioned_account')
            try:
                if action == 'approve':
                    approve_access_request(acc_req, request.user, comment, provisioned_account)
                    messages.success(request, "Solicitud aprobada correctamente.")
                elif action == 'reject':
                    reject_access_request(acc_req, request.user, comment)
                    messages.success(request, "Solicitud rechazada.")
            except Exception as e:
                messages.error(request, f"Error al procesar la solicitud: {str(e)}")
            return redirect('servicedesk:request_list')
    else:
        form = AccessRequestReviewForm(instance=acc_req) if can_review else None

    return render(request, 'portal/servicedesk/request_detail.html', {
        'request_obj': acc_req,
        'form': form,
        'can_review': can_review
    })
