from django.core.management.base import BaseCommand

from core.services.permissions import expire_overdue_permission_grants


class Command(BaseCommand):
    help = "Expira automáticamente los DataSourcePermissionGrant vencidos y registra eventos EXPIRE."

    def handle(self, *args, **options):
        expired_count = expire_overdue_permission_grants()
        self.stdout.write(
            self.style.SUCCESS(f"Expired {expired_count} overdue permission grant(s).")
        )
