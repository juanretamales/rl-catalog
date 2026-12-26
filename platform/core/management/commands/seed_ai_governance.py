from django.core.management.base import BaseCommand

from core.services.ai_governance_seed import seed_ai_governance


class Command(BaseCommand):
    help = "Siembra de forma idempotente tipos, clasificaciones y roles de gobernanza de IA."

    def handle(self, *args, **options):
        summary = seed_ai_governance()
        self.stdout.write(
            self.style.SUCCESS(
                "Seed AI Governance completado: "
                f"DataSourceType(+{summary['datasource_types_created']}), "
                f"Classification(+{summary['classifications_created']}), "
                f"ClassificationOption(+{summary['classification_options_created']}), "
                f"GovernanceRole(+{summary['governance_roles_created']})."
            )
        )
