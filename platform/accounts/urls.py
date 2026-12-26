from django.urls import path
from django.contrib.auth import views as auth_views
from .views.profile_views import profile_view, profile_edit

urlpatterns = [
    path("", profile_view, name="perfil"),
    path("editar/", profile_edit, name="profile_edit"),
    path("cambiar-password/", auth_views.PasswordChangeView.as_view(template_name="accounts/password_change.html"), name="password_change"),
    path("cambiar-password/ok/", auth_views.PasswordChangeDoneView.as_view(template_name="accounts/password_change_done.html"), name="password_change_done"),
]
