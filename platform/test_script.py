from django.test import RequestFactory
from panel.views.datasource_views import datasource_create_view
from django.contrib.auth import get_user_model

u = get_user_model().objects.first()

for nt in ['target', 'database', 'schema', 'table']:
    req = RequestFactory().get(f'/panel/datasource/create/?name=public&probe_target=foo&probe_node=1&node_type={nt}&connector=postgresql')
    req.user = u
    resp = datasource_create_view(req)
    selected = 'selected' in resp.content.decode('utf-8')
    print(f"{nt}: {selected}")
