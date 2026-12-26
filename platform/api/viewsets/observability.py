from rest_framework import viewsets

from api.permissions import CoreModelPermission
from api.serializers import DataSourceHealthMetricSerializer
from core.models import DataSource, DataSourceHealthMetric
from core.utils.datasource_visibility import filter_visible_datasources


class DataSourceHealthMetricViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ES: ViewSet de solo lectura para consultar métricas históricas de salud y frescura.
    EN: Read-only ViewSet to query historical health and freshness metrics.
    """

    queryset = DataSourceHealthMetric.objects.select_related(
        "datasource", "probe_node"
    ).all()
    serializer_class = DataSourceHealthMetricSerializer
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

        freshness = params.get("freshness_status")
        if freshness:
            qs = qs.filter(freshness_status=freshness.upper())

        is_up = params.get("is_up")
        if is_up is not None and is_up != "":
            normalized = str(is_up).strip().lower()
            if normalized in {"true", "1"}:
                qs = qs.filter(is_up=True)
            elif normalized in {"false", "0"}:
                qs = qs.filter(is_up=False)

        metric_date = params.get("metric_date")
        if metric_date:
            qs = qs.filter(metric_date=metric_date)

        return qs
