from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
)
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from core.models import DataSource
from api.serializers import (
    DataSourceListSerializer,
    DataSourceDetailSerializer,
    DataSourceWriteSerializer,
    DataSourceSummarySerializer,
)
from api.viewsets.base import CoreModelViewSet
from core.utils.probe_client import ProbeClient, ProbeClientError


@extend_schema_view(
    list=extend_schema(
        tags=["DataSources"],
        summary="Listar datasources",
        description=(
            "Retorna una lista paginada de datasources visibles para el usuario "
            "según su rol y permisos."
        ),
        parameters=[
            OpenApiParameter(
                name="search",
                type=str,
                location=OpenApiParameter.QUERY,
                description="Texto para buscar por nombre o metadatos.",
            ),
            OpenApiParameter(
                name="status",
                type=str,
                location=OpenApiParameter.QUERY,
                description="Filtra por estado, por ejemplo PUBLISHED o DRAFT.",
            ),
            OpenApiParameter(
                name="page",
                type=int,
                location=OpenApiParameter.QUERY,
                description="Número de página.",
            ),
            OpenApiParameter(
                name="page_size",
                type=int,
                location=OpenApiParameter.QUERY,
                description="Tamaño de página.",
            ),
        ],
        responses={
            200: DataSourceListSerializer,
            401: OpenApiResponse(description="No autenticado"),
            403: OpenApiResponse(description="Sin permisos"),
        },
        examples=[
            OpenApiExample(
                "Listado exitoso",
                value={
                    "count": 2,
                    "next": None,
                    "previous": None,
                    "results": [
                        {
                            "id": 1,
                            "name": "ERP Finanzas",
                            "status": "PUBLISHED",
                        },
                        {
                            "id": 2,
                            "name": "API RRHH",
                            "status": "DRAFT",
                        },
                    ],
                },
                response_only=True,
                status_codes=["200"],
            )
        ],
    ),
    retrieve=extend_schema(
        tags=["DataSources"],
        summary="Obtener datasource",
        description="Retorna el detalle completo de un datasource por su ID.",
        responses={
            200: DataSourceDetailSerializer,
            404: OpenApiResponse(description="No encontrado"),
        },
    ),
    create=extend_schema(
        tags=["DataSources"],
        summary="Crear datasource",
        description="Crea un nuevo datasource.",
        request=DataSourceWriteSerializer,
        responses={
            201: DataSourceDetailSerializer,
            400: OpenApiResponse(description="Error de validación"),
        },
        examples=[
            OpenApiExample(
                "Body create",
                value={
                    "name": "Nuevo catálogo de clientes",
                    "description": "Fuente consolidada del dominio comercial",
                    "status": "DRAFT",
                },
                request_only=True,
            )
        ],
    ),
    partial_update=extend_schema(
        tags=["DataSources"],
        summary="Actualizar parcialmente datasource",
        description="Actualiza solo los campos enviados.",
        request=DataSourceWriteSerializer,
        responses={
            200: DataSourceDetailSerializer,
            400: OpenApiResponse(description="Error de validación"),
            404: OpenApiResponse(description="No encontrado"),
        },
    ),
    destroy=extend_schema(
        tags=["DataSources"],
        summary="Eliminar datasource",
        description="Realiza eliminación lógica o física según la política del sistema.",
        responses={
            204: OpenApiResponse(description="Eliminado correctamente"),
            403: OpenApiResponse(description="Sin permisos"),
            404: OpenApiResponse(description="No encontrado"),
        },
    ),
)
class DataSourceViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar DataSources. Hereda de CoreModelViewSet para gobernanza y soft delete.
    EN: ViewSet to manage DataSources. Inherits from CoreModelViewSet for governance and soft delete.
    """
    queryset = DataSource.objects.all()
    serializer_class = DataSourceDetailSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        from core.utils.datasource_visibility import filter_visible_datasources
        return filter_visible_datasources(qs, self.request.user)
        
    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        datasource = self.get_object()
        
        from core.models import DataSourceAccessEvent
        
        def get_client_ip(request):
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                return x_forwarded_for.split(',')[0]
            return request.META.get('REMOTE_ADDR')
            
        DataSourceAccessEvent.objects.create(
            datasource=datasource,
            user=request.user if request.user.is_authenticated else None,
            action=DataSourceAccessEvent.Action.API_CALL,
            result=DataSourceAccessEvent.Result.SUCCESS,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        return response

    def get_serializer_class(self):
        if self.action == "list":
            return DataSourceListSerializer
        if self.action in ["create", "update", "partial_update"]:
            return DataSourceWriteSerializer
        return DataSourceDetailSerializer

    @extend_schema(
        tags=["DataSource Views"],
        summary="Resumen de datasources",
        description="Vista optimizada para consumo de dashboard o catálogo.",
        responses={200: DataSourceSummarySerializer(many=True)},
    )
    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        data = []
        return Response(data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["DataSource Views"],
        summary="Salud del datasource",
        description="Obtiene las métricas de monitoreo desde el Probe asociado, si está configurado.",
        responses={
            200: OpenApiResponse(description="Métricas obtenidas correctamente"),
            404: OpenApiResponse(description="No configurado o Probe no responde")
        },
    )
    @action(detail=True, methods=["get"], url_path="health")
    def health(self, request, pk=None):
        datasource = self.get_object()
        
        if not hasattr(datasource, 'probe_link') or not datasource.probe_link.is_health_check_enabled:
            return Response(
                {"error": "El DataSource no tiene monitoreo de salud habilitado."},
                status=status.HTTP_404_NOT_FOUND
            )
            
        try:
            client = ProbeClient(datasource.probe_link.probe_node.code)
            metrics = client.get_metrics(datasource.probe_link.probe_target)
            return Response(metrics, status=status.HTTP_200_OK)
        except ProbeClientError as e:
            return Response(
                {"error": "No se pudo comunicar con el Probe", "details": str(e)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            return Response(
                {"error": "Error inesperado al consultar salud", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @extend_schema(
        tags=["DataSource Views"],
        summary="Obtener targets de sincronización",
        description="Retorna la lista de datasources que tienen un probe_link configurado para que el worker los sincronice.",
        responses={200: OpenApiResponse(description="Lista de targets obtenida correctamente")}
    )
    @action(detail=False, methods=["get"], url_path="sync-targets")
    def sync_targets(self, request):
        from core.models import DataSourceProbeLink
        links = DataSourceProbeLink.objects.select_related('datasource', 'probe_node').all()
        
        targets = []
        for link in links:
            targets.append({
                "datasource_id": link.datasource.id,
                "probe_node_code": link.probe_node.code,
                "probe_target": link.probe_target,
                "base_url": link.probe_node.base_url,
                "probe_id": link.probe_node.probe_id,
                "key_id": link.probe_node.key_id
            })
            
        return Response({"targets": targets}, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["DataSource Views"],
        summary="Sincronizar metadatos del catálogo",
        description="Recibe el payload masivo desde el Worker y hace upsert de estructuras y campos.",
        responses={
            200: OpenApiResponse(description="Sincronización completada exitosamente"),
            400: OpenApiResponse(description="El payload es inválido"),
        },
    )
    @action(detail=True, methods=["post"], url_path="sync-metadata")
    def sync_metadata(self, request, pk=None):
        datasource = self.get_object()
        catalog_data = request.data.get("catalog")
        
        if not catalog_data:
            return Response({"error": "No 'catalog' field found in payload"}, status=status.HTTP_400_BAD_REQUEST)
            
        from core.services.datasource.sync import SyncDataSourceMetadataService
        
        service = SyncDataSourceMetadataService(datasource=datasource, user=request.user if request.user.is_authenticated else None)
        try:
            stats = service.sync_catalog(catalog_data)
            return Response({"message": "Sincronización completada exitosamente", "stats": stats}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": "Error durante la sincronización", "details": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @extend_schema(
        tags=["DataSource Views"],
        summary="Grafo de linaje",
        description="Retorna nodos y aristas (relaciones) de 1 nivel de profundidad para visualización en grafos.",
        responses={
            200: OpenApiResponse(description="Grafo generado correctamente"),
        },
    )
    @action(detail=True, methods=["get"], url_path="lineage")
    def lineage(self, request, pk=None):
        datasource = self.get_object()
        from core.models import DataSourceRelation
        from django.db.models import Q
        
        # 1-level depth relations
        relations = DataSourceRelation.objects.filter(
            Q(from_datasource=datasource) | Q(to_datasource=datasource)
        ).select_related(
            'from_datasource__data_source_type',
            'to_datasource__data_source_type',
        )
        
        nodes = {}
        edges = []
        
        # Center node
        nodes[str(datasource.code)] = {
            "id": str(datasource.code),
            "type": "default",
            "label": datasource.name,
            "data": {"label": datasource.name, "is_center": True, "type": datasource.data_source_type.name if datasource.data_source_type else "Source"},
            "position": {"x": 250, "y": 200},
        }
        
        x_in = 50
        y_in = 50
        x_out = 450
        y_out = 50
        
        for rel in relations:
            from_ds = rel.from_datasource
            to_ds = rel.to_datasource
            
            if str(from_ds.code) not in nodes:
                nodes[str(from_ds.code)] = {
                    "id": str(from_ds.code),
                    "type": "default",
                    "label": from_ds.name,
                    "data": {"label": from_ds.name, "is_center": False, "type": from_ds.data_source_type.name if from_ds.data_source_type else "Source"},
                    "position": {"x": x_in, "y": y_in},
                }
                y_in += 100
                
            if str(to_ds.code) not in nodes:
                nodes[str(to_ds.code)] = {
                    "id": str(to_ds.code),
                    "type": "default",
                    "label": to_ds.name,
                    "data": {"label": to_ds.name, "is_center": False, "type": to_ds.data_source_type.name if to_ds.data_source_type else "Source"},
                    "position": {"x": x_out, "y": y_out},
                }
                y_out += 100
                
            edges.append({
                "id": f"edge-{rel.id}",
                "source": str(from_ds.code),
                "target": str(to_ds.code),
                "label": rel.get_relation_type_display(),
                "animated": True,
            })
            
        return Response({
            "nodes": list(nodes.values()),
            "edges": edges
        }, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["DataSource Views"],
        summary="Grafo global de linaje",
        description="Retorna el grafo global de todos los datasources y artifacts interconectados.",
        responses={
            200: OpenApiResponse(description="Grafo global generado correctamente"),
        },
    )
    @action(detail=False, methods=["get"], url_path="global-lineage")
    def global_lineage(self, request):
        from core.models import DataSource, Artifact, DataSourceRelation
        from core.utils.datasource_visibility import filter_visible_datasources
        import random
        
        visible_ds_qs = filter_visible_datasources(DataSource.objects.all(), request.user)
        visible_ds_map = {str(ds.code): ds for ds in visible_ds_qs.select_related('data_source_type')}
        
        artifacts = Artifact.objects.filter(status=Artifact.Status.CREATED).prefetch_related('inputs', 'outputs')
        relations = DataSourceRelation.objects.all().select_related('from_datasource', 'to_datasource')
        
        nodes = {}
        edges = []
        
        for code, ds in visible_ds_map.items():
            nodes[f"ds-{code}"] = {
                "id": f"ds-{code}",
                "type": "default",
                "label": ds.name,
                "data": {
                    "label": ds.name, 
                    "type": ds.data_source_type.name if ds.data_source_type else "Source",
                    "is_datasource": True
                },
                "position": {"x": random.randint(0, 800), "y": random.randint(0, 600)},
            }
            
        for art in artifacts:
            nodes[f"art-{art.id}"] = {
                "id": f"art-{art.id}",
                "type": "default",
                "label": art.name,
                "data": {
                    "label": art.name, 
                    "type": art.get_artifact_type_display(),
                    "is_artifact": True
                },
                "position": {"x": random.randint(0, 800), "y": random.randint(0, 600)},
            }
            
            for ds_in in art.inputs.all():
                if str(ds_in.code) in visible_ds_map:
                    edges.append({
                        "id": f"edge-in-{art.id}-{ds_in.id}",
                        "source": f"ds-{ds_in.code}",
                        "target": f"art-{art.id}",
                        "label": "Input",
                        "animated": True,
                    })
                    
            for ds_out in art.outputs.all():
                if str(ds_out.code) in visible_ds_map:
                    edges.append({
                        "id": f"edge-out-{art.id}-{ds_out.id}",
                        "source": f"art-{art.id}",
                        "target": f"ds-{ds_out.code}",
                        "label": "Output",
                        "animated": True,
                    })
                    
        for rel in relations:
            from_code = str(rel.from_datasource.code)
            to_code = str(rel.to_datasource.code)
            if from_code in visible_ds_map and to_code in visible_ds_map:
                edges.append({
                    "id": f"edge-ds-{rel.id}",
                    "source": f"ds-{from_code}",
                    "target": f"ds-{to_code}",
                    "label": rel.get_relation_type_display(),
                    "animated": True,
                })
                
        return Response({
            "nodes": list(nodes.values()),
            "edges": edges
        }, status=status.HTTP_200_OK)
