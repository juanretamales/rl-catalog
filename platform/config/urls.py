"""
URL configuration for rl project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # YOUR PATTERNS
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # Optional UI:
    path('api/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    path('api/', include('api.urls')), # Logica extra
    path('api/', include('core.urls')), # Los CRUD de los modelos
    # Otros plugin
    path('martor/', include('martor.urls')),
]

from django.conf import settings
if getattr(settings, 'FEATURE_SERVICEDESK_ENABLED', False):
    urlpatterns += [
        path('servicedesk/', include('servicedesk.urls', namespace='servicedesk')),
    ]


urlpatterns.append(
    path('perfil/', include('accounts.urls')),
)
urlpatterns.append(
    path('accounts/', include('accounts.auth_urls')),
)
urlpatterns.append(
    path('', include('portal.urls')),
)

