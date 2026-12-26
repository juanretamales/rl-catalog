from rest_framework import mixins, viewsets

from api.permissions import CoreModelPermission
from api.serializers import DataQualityMetricSerializer
from core.models import DataQualityMetric, DataSource
from core.utils.datasource_visibility import filter_visible_datasources


class DataQualityMetricViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    ES: ViewSet para listar, consultar y registrar métricas de calidad de datos.
    EN: ViewSet to list, retrieve, and record data quality metrics.
    """

    queryset = DataQualityMetric.objects.select_related(
        "datasource",
        "structure",
        "field",
        "artifact",
    ).all()
    serializer_class = DataQualityMetricSerializer
    permission_classes = [CoreModelPermission]

    def get_queryset(self):
        qs = super().get_queryset()
        if getattr(self, "swagger_fake_view", False):
            return qs

        visible_ds = filter_visible_datasources(
            DataSource.objects.all(), self.request.user
        )
        qs = qs.filter(datasource__in=visible_ds)

        params = self.request.query_params
        datasource_param = params.get("datasource")
        if datasource_param:
            if datasource_param.isdigit():
                qs = qs.filter(datasource_id=int(datasource_param))
            else:
                qs = qs.filter(datasource__code=datasource_param)

        for fk_param in ("structure", "field", "artifact"):
            raw_val = params.get(fk_param)
            if raw_val and raw_val.isdigit():
                qs = qs.filter(**{f"{fk_param}_id": int(raw_val)})

        status_param = params.get("status")
        if status_param:
            qs = qs.filter(status=status_param.strip().upper())

        metric_date = params.get("metric_date")
        if metric_date:
            qs = qs.filter(metric_date=metric_date)

        return qs
