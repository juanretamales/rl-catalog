from django.shortcuts import render
from django.db.models import Q
from core.models import DataSource, DataDomain, Organization, GlossaryTerm
from core.utils.datasource_visibility import filter_visible_datasources

def global_search_view(request):
    """
    ES:
    Vista para búsqueda transversal (DataSources, Dominios, Organizaciones, Glosario).
    Se activa desde el topbar o desde el inicio.
    
    EN:
    Cross-model search view (DataSources, Domains, Organizations, Glossary).
    Triggered from the topbar or home page.
    """
    query = request.GET.get('q', '').strip()
    
    results = {
        'datasources': [],
        'organizations': [],
        'domains': [],
        'glossary': [],
        'total': 0
    }
    
    if query:
        # Buscar en DataSources (solo visibles para el usuario)
        ds_qs = DataSource.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        ).select_related('data_source_type', 'visibility_level')
        
        # Filtro de visibilidad
        ds_qs = filter_visible_datasources(ds_qs, request.user)
        results['datasources'] = ds_qs[:10]  # Limitar a 10 resultados para la vista general
        
        # Buscar en Organizaciones
        org_qs = Organization.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        )
        results['organizations'] = org_qs[:10]
        
        # Buscar en Dominios
        domain_qs = DataDomain.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        )
        results['domains'] = domain_qs[:10]
        
        # Buscar en Glosario (Términos)
        glossary_qs = GlossaryTerm.objects.filter(
            Q(name__icontains=query) |
            Q(definition__icontains=query)
        ).select_related('glossary')
        results['glossary'] = glossary_qs[:10]
        
        # Calcular total encontrado en esta página de resumen
        results['total'] = len(results['datasources']) + len(results['organizations']) + len(results['domains']) + len(results['glossary'])

    context = {
        'query': query,
        'results': results,
    }
    
    return render(request, 'portal/site/catalog/search_results.html', context)
