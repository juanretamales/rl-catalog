from django.core.management.base import BaseCommand, CommandError

from core.models import DataSourceProbeLink
from core.services.observability import sync_all_linked_datasources, sync_datasource_health


class Command(BaseCommand):
    help = "Sincroniza métricas diarias de salud, disponibilidad y frescura desde los nodos RL Probe."

    def add_arguments(self, parser):
        parser.add_argument(
            "--date",
            type=str,
            default=None,
            help="Fecha objetivo en formato YYYYMMDD (por defecto: fecha actual).",
        )
        parser.add_argument(
            "--datasource",
            type=str,
            default=None,
            help="Código opcional de un DataSource específico a sincronizar.",
        )

    def handle(self, *args, **options):
        date_str = options.get("date")
        datasource_code = options.get("datasource")

        if datasource_code:
            link = (
                DataSourceProbeLink.objects.select_related("datasource", "probe_node")
                .filter(datasource__code=datasource_code)
                .first()
            )
            if link is None:
                raise CommandError(
                    f"No existe DataSourceProbeLink para el DataSource '{datasource_code}'."
                )
            metric = sync_datasource_health(link, date_str=date_str)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Synced {metric.datasource.code} ({metric.metric_date}): "
                    f"uptime={metric.uptime_percentage:.1f}%, freshness={metric.freshness_status}"
                )
            )
            return

        result = sync_all_linked_datasources(date_str=date_str)
        self.stdout.write(
            self.style.SUCCESS(
                f"Health sync completed: {result['synced']}/{result['total']} synced, "
                f"{len(result['errors'])} error(s)."
            )
        )
        for err in result["errors"]:
            self.stderr.write(
                self.style.WARNING(
                    f"Failed {err['datasource']} ({err['target']} @ {err['probe_node']}): {err['error']}"
                )
            )
