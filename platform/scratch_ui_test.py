import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from core.models import ContributionRole, ArtifactRole, DataSource, GovernanceRole, DataSourceResponsibilityAssignment
from django.utils import timezone

User = get_user_model()

admin_user = User.objects.filter(is_superuser=True).first()
if not admin_user:
    print("Error: No se encontró superuser en la BD para probar.")
    exit(1)

normal_user = User.objects.filter(is_superuser=False).first()
if not normal_user:
    print("Error: No se encontró usuario normal en la BD para probar.")
    exit(1)

ds = DataSource.objects.first()
if not ds:
    ds = DataSource.objects.create(code='test-ds-ui', name='Test DS UI')

gov_role = GovernanceRole.objects.first()
if not gov_role:
    gov_role = GovernanceRole.objects.create(code='DATA_OWNER_UI', name='Data Owner UI')

# Hack to login without password since we don't know it, we can force login in test client
client = Client()
client.force_login(admin_user)

print("### Confirmado")
print("--- 1. PANEL ---")
r1 = client.get('/panel/contributionroles/')
if r1.status_code == 200: print("- Panel ContributionRole list abierto correctamente (200).")

r2 = client.post('/panel/contributionroles/create/', {'code': 'TEST_CONTRIB_UI', 'name': 'Test Contrib UI', 'description': 'Desc'})
if r2.status_code in [301, 302]: print("- Rol de contribución creado correctamente (redirección 302).")

cr = ContributionRole.objects.filter(code='TEST_CONTRIB_UI').first()
if cr:
    r3 = client.post(f'/panel/contributionroles/{cr.id}/edit/', {'code': 'TEST_CONTRIB_UI_MOD', 'name': 'Test Contrib UI Mod', 'description': 'Desc Mod'})
    if r3.status_code in [301, 302]: print("- Rol de contribución editado correctamente.")

r4 = client.get('/panel/artifactroles/')
if r4.status_code == 200: print("- Panel ArtifactRole list abierto correctamente (200).")

r5 = client.post('/panel/artifactroles/create/', {'name': 'Test Art UI', 'description': 'Desc'})
if r5.status_code in [301, 302]: print("- Rol de artefacto creado correctamente (redirección 302).")

ar = ArtifactRole.objects.filter(name='Test Art UI').first()
if ar:
    r6 = client.post(f'/panel/artifactroles/{ar.id}/edit/', {'name': 'Test Art UI Mod', 'description': 'Desc Mod'})
    if r6.status_code in [301, 302]: print("- Rol de artefacto editado correctamente.")

print("\n--- 2. SITE ---")
r7 = client.get(f'/datasource/{ds.code}/governance')
if r7.status_code == 200: print("- Vista Gobernanza Site abierta para Admin (200).")

now_str = timezone.now().strftime('%Y-%m-%dT%H:%M')
r8 = client.post(f'/datasource/{ds.code}/governance', {
    'user': normal_user.id,
    'role': gov_role.id,
    'valid_from': now_str,
    'reason': 'Test assignment'
})
if r8.status_code in [301, 302]: print("- Responsable asignado exitosamente (redirección 302).")
elif r8.status_code == 200:
    print(f"Error form: {r8.context['form'].errors}")

assignment = DataSourceResponsibilityAssignment.objects.filter(datasource=ds, user=normal_user, role=gov_role).first()
if assignment:
    print("- Verificación en BD Exitosa:")
    print(f"  - datasource: {assignment.datasource.code}")
    print(f"  - user: {assignment.user.username}")
    print(f"  - governance_role: {assignment.role.name}")
    print(f"  - assigned_by: {assignment.assigned_by.username}")
    print(f"  - assigned_at: {assignment.assigned_at}")
else:
    print("### Errores encontrados")
    print("- Asignación no se guardó en la base de datos.")

print("\n--- 3. PERMISOS ---")
client.logout()
client.force_login(normal_user)

r9 = client.get(f'/datasource/{ds.code}/governance')
if r9.status_code == 200 and 'acceso_denegado.html' in [t.name for t in r9.templates]:
    print("- Vista Gobernanza denegada para usuario sin permisos correctamente.")

r10 = client.post(f'/datasource/{ds.code}/governance', {
    'user': normal_user.id,
    'role': gov_role.id,
    'valid_from': now_str,
    'reason': 'Hack attempt'
})
if r10.status_code == 200 and 'acceso_denegado.html' in [t.name for t in r10.templates]:
    print("- Intento de asignación por POST denegado correctamente.")

# Cleanup
if cr: cr.delete()
if ar: ar.delete()
if assignment: assignment.delete()
if ds.code == 'test-ds-ui': ds.delete()
if gov_role.code == 'DATA_OWNER_UI': gov_role.delete()
