import os
import sys
import django

# Configurar Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import (
    Organization, DataDomain, DataSourceType, VisibilityLevel, Licence, Tag,
    DataSource, Glossary, GlossaryTerm, User
)

def create_demo_data():
    print("Iniciando carga de datos de demostración para OmniCorp...")

    # Usuarios Base (crear uno dummy si no existe para asignarlo como dueño/responsable si se requiere)
    admin_user, _ = User.objects.get_or_create(
        username='admin',
        defaults={'email': 'admin@omnicorp.test', 'first_name': 'Admin', 'is_staff': True, 'is_superuser': True}
    )

    # 1. Etiquetas (Tags)
    tags_data = [
        ("PII", "Información Personal Identificable (ej: RUT, Nombres).", "danger"),
        ("Confidencial", "Uso estrictamente interno. No divulgar.", "warning"),
        ("Financiero", "Datos relacionados a contabilidad y pagos.", "success"),
        ("Logística", "Operaciones de la cadena de suministro.", "info"),
        ("Público", "Datos abiertos sin restricción.", "primary"),
    ]
    tags_objs = []
    for t_name, t_desc, t_color in tags_data:
        tag, _ = Tag.objects.get_or_create(name=t_name, defaults={'description': t_desc, 'metadata': {'color': t_color}})
        tags_objs.append(tag)

    # 2. Niveles de Visibilidad
    vis_public, _ = VisibilityLevel.objects.get_or_create(
        code='PUB', defaults={'name': 'Público', 'description': 'Visible por todos.'}
    )
    vis_internal, _ = VisibilityLevel.objects.get_or_create(
        code='INT', defaults={'name': 'Interno', 'description': 'Solo personal autorizado.'}
    )

    # 3. Licencias
    lic_internal, _ = Licence.objects.get_or_create(
        code='OMNI-INT', defaults={'name': 'OmniCorp Internal Use', 'description': 'Propiedad exclusiva de OmniCorp.'}
    )

    # 4. Organizaciones (Jerarquía)
    org_root, _ = Organization.objects.get_or_create(code='OMNICORP', defaults={'name': 'OmniCorp Global'})
    
    org_it, _ = Organization.objects.get_or_create(
        code='IT', defaults={'name': 'Tecnología de la Información', 'parent': org_root}
    )
    org_fin, _ = Organization.objects.get_or_create(
        code='FINANCE', defaults={'name': 'Finanzas y Contabilidad', 'parent': org_root}
    )
    org_ops, _ = Organization.objects.get_or_create(
        code='OPS', defaults={'name': 'Operaciones y Logística', 'parent': org_root}
    )
    org_mkt, _ = Organization.objects.get_or_create(
        code='MKT', defaults={'name': 'Marketing y Ventas', 'parent': org_root}
    )

    # 5. Dominios de Datos
    dom_customer, _ = DataDomain.objects.get_or_create(
        code='CUST', defaults={'name': 'Clientes', 'icon': 'bi-people'}
    )
    dom_supply, _ = DataDomain.objects.get_or_create(
        code='SUPPLY', defaults={'name': 'Cadena de Suministro', 'icon': 'bi-truck'}
    )
    dom_finance, _ = DataDomain.objects.get_or_create(
        code='FIN_DOM', defaults={'name': 'Finanzas', 'icon': 'bi-bank'}
    )
    dom_product, _ = DataDomain.objects.get_or_create(
        code='PROD', defaults={'name': 'Catálogo de Productos', 'icon': 'bi-box'}
    )

    # 6. Tipos de DataSources
    type_pg, _ = DataSourceType.objects.get_or_create(code='POSTGRES', defaults={'name': 'PostgreSQL Database'})
    type_api, _ = DataSourceType.objects.get_or_create(code='REST_API', defaults={'name': 'RESTful API'})
    type_s3, _ = DataSourceType.objects.get_or_create(code='S3', defaults={'name': 'Amazon S3 Bucket'})
    type_dw, _ = DataSourceType.objects.get_or_create(code='SNOWFLAKE', defaults={'name': 'Snowflake Data Warehouse'})

    # 7. DataSources Ficticios
    datasources_data = [
        {
            'code': 'DS-CRM-001',
            'name': 'Salesforce CRM DB Replica',
            'description': 'Réplica en tiempo real de la base de datos de CRM. Contiene perfiles de clientes, historial de compras y tickets de soporte.',
            'type': type_pg,
            'vis': vis_internal,
            'lic': lic_internal,
            'org': org_mkt,
            'dom': dom_customer,
            'tags': [tags_objs[0], tags_objs[1]] # PII, Confidencial
        },
        {
            'code': 'DS-ERP-002',
            'name': 'SAP Finance Data Warehouse',
            'description': 'Data warehouse analítico con todo el historial financiero, pagos a proveedores y nómina.',
            'type': type_dw,
            'vis': vis_internal,
            'lic': lic_internal,
            'org': org_fin,
            'dom': dom_finance,
            'tags': [tags_objs[2], tags_objs[1]] # Financiero, Confidencial
        },
        {
            'code': 'DS-LOG-003',
            'name': 'Fleet Tracking API',
            'description': 'API REST que entrega telemetría y geolocalización en tiempo real de los camiones de despacho OmniCorp.',
            'type': type_api,
            'vis': vis_public,
            'lic': lic_internal,
            'org': org_ops,
            'dom': dom_supply,
            'tags': [tags_objs[3]] # Logistica
        },
        {
            'code': 'DS-PROD-004',
            'name': 'Global Product Catalog Images',
            'description': 'Bucket de S3 con imágenes en alta resolución de todo el inventario público de productos.',
            'type': type_s3,
            'vis': vis_public,
            'lic': lic_internal,
            'org': org_mkt,
            'dom': dom_product,
            'tags': [tags_objs[4]] # Publico
        },
        {
            'code': 'DS-IT-005',
            'name': 'Active Directory Employee Dump',
            'description': 'Volcado nocturno de los empleados de OmniCorp, posiciones, gerencias y correos electrónicos.',
            'type': type_pg,
            'vis': vis_internal,
            'lic': lic_internal,
            'org': org_it,
            'dom': dom_customer,
            'tags': [tags_objs[0]] # PII
        },
    ]

    print("Creando DataSources...")
    for ds_dict in datasources_data:
        ds, created = DataSource.objects.get_or_create(
            code=ds_dict['code'],
            defaults={
                'name': ds_dict['name'],
                'description': ds_dict['description'],
                'data_source_type': ds_dict['type'],
                'visibility_level': ds_dict['vis'],
                'licence': ds_dict['lic'],
                'status': 'ACTIVE',
                'created_by': admin_user,
            }
        )
        if created:
            # Asignar a Organización
            from core.models import DataSourceOrganization, DataSourceDomain
            DataSourceOrganization.objects.get_or_create(datasource=ds, organization=ds_dict['org'])
            # Asignar a Dominio
            DataSourceDomain.objects.get_or_create(datasource=ds, domain=ds_dict['dom'], is_primary=True)
            # Agregar Tags
            for tag in ds_dict['tags']:
                ds.tags.add(tag)

    # 8. Glosarios y Términos
    glos_biz, _ = Glossary.objects.get_or_create(code='GLOS-BIZ', defaults={'name': 'Glosario de Negocio OmniCorp', 'description': 'Términos estándar transversales a la compañía.'})
    
    terms_data = [
        ("Churn Rate", "Porcentaje de clientes que dejan de comprar en un periodo de 6 meses."),
        ("Lead Time", "Tiempo que transcurre desde que se emite una orden de compra hasta que llega a la bodega."),
        ("EBITDA", "Beneficios antes de intereses, impuestos, depreciación y amortización."),
        ("SKU", "Stock Keeping Unit. Código único asignado a cada producto vendible."),
    ]
    for term_name, term_desc in terms_data:
        # Generar un slug simple
        slug = term_name.lower().replace(" ", "-")
        GlossaryTerm.objects.get_or_create(
            glossary=glos_biz,
            code=slug,
            defaults={'name': term_name, 'definition': term_desc, 'status': 'APPROVED'}
        )

    print("✅ ¡Población de datos finalizada exitosamente! Revisa el catálogo ahora.")

if __name__ == '__main__':
    create_demo_data()
