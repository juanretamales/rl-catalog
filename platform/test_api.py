import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.test import Client
from core.models import User

c = Client()
user = User.objects.first()
if user:
    c.force_login(user)
else:
    print("No users found")

resp = c.get('/api/datasources/global-lineage/')
print("Status:", resp.status_code)
import json
try:
    print("Content:", json.dumps(resp.json(), indent=2))
except:
    print("Content (raw):", resp.content)
