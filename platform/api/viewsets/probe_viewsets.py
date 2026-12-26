from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from core.models import (
    RLProbeNode,
    DataSourceProbeLink,
    DataSourceProbeUser,
    DataSource
)
from api.serializers import (
    RLProbeNodeSerializer,
    DataSourceProbeLinkSerializer,
    DataSourceProbeUserSerializer
)
from api.viewsets.base import CoreModelViewSet
from core.utils.probe_client import ProbeClient, ProbeClientError, extract_probe_users
from core.utils.user_mapping_utils import suggest_local_user


class RLProbeNodeViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar Nodos Probe.
    EN: ViewSet to manage Probe Nodes.
    """
    queryset = RLProbeNode.objects.all()
    serializer_class = RLProbeNodeSerializer


class DataSourceProbeLinkViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar el enlace entre un DataSource y un Target en un Probe.
    EN: ViewSet to manage the link between a DataSource and a Target in a Probe.
    """
    queryset = DataSourceProbeLink.objects.all()
    serializer_class = DataSourceProbeLinkSerializer


class DataSourceProbeUserViewSet(CoreModelViewSet):
    """
    ES: ViewSet para gestionar los usuarios obtenidos desde un Probe y su mapeo.
    EN: ViewSet to manage users obtained from a Probe and their mapping.
    """
    queryset = DataSourceProbeUser.objects.all()
    serializer_class = DataSourceProbeUserSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        datasource_id = self.request.query_params.get('datasource', None)
        if datasource_id:
            qs = qs.filter(datasource_id=datasource_id)
        return qs

    @action(detail=False, methods=["post"], url_path="sync")
    def sync(self, request):
        """
        ES: Se conecta al Probe configurado para el DataSource, obtiene los usuarios y genera/actualiza el mapeo.
        EN: Connects to the configured Probe for the DataSource, fetches users and generates/updates mapping.
        """
        datasource_code = request.data.get("datasource_code")
        if not datasource_code:
            return Response({"error": "Falta el parámetro datasource_code."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            datasource = DataSource.objects.get(code=datasource_code)
        except DataSource.DoesNotExist:
            return Response({"error": "DataSource no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        if not hasattr(datasource, 'probe_link'):
            return Response({"error": "DataSource no está enlazado a ningún Probe."}, status=status.HTTP_400_BAD_REQUEST)

        probe_link = datasource.probe_link
        
        try:
            client = ProbeClient(probe_link.probe_node.code)
            # Solicitar 'users' al probe
            probe_response = client.query(target=probe_link.probe_target, resources=['users'])
            probe_users_list = extract_probe_users(probe_response)
        except ProbeClientError as e:
            return Response(
                {"error": "Fallo al contactar al RL Probe.", "details": str(e)}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        synced_count = 0
        new_users = 0
        
        # Guardar en base de datos
        for pu in probe_users_list:
            p_username = pu.get('username')
            if not p_username:
                continue
                
            obj, created = DataSourceProbeUser.objects.get_or_create(
                datasource=datasource,
                probe_username=p_username
            )
            
            # Intento de autocompletado si no está mapeado y recién fue creado
            if created and obj.user is None:
                suggested_user = suggest_local_user(p_username)
                if suggested_user:
                    obj.user = suggested_user
                    obj.save()

            if created:
                new_users += 1
            synced_count += 1
            
        return Response({
            "message": f"Sincronización completada. Se revisaron {synced_count} usuarios.",
            "new_users_added": new_users
        }, status=status.HTTP_200_OK)
