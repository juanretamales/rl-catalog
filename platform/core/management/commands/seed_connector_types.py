from django.core.management.base import BaseCommand

from core.services.connector_types_seed import seed_connector_types


class Command(BaseCommand):
    help = "Siembra de forma idempotente los DataSourceType correspondientes a los conectores de rl-probe."

    def handle(self, *args, **options):
        summary = seed_connector_types()
        self.stdout.write(
            self.style.SUCCESS(
                f"Conectores sembrados: {summary['roots_created']} categorías nuevas, "
                f"{summary['subtypes_created']} subtipos nuevos "
                f"(total gestionados: {summary['total_subtypes']})."
            )
        )
