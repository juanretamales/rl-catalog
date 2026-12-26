"""
core/forms/userForm.py

Formularios relacionados con usuarios del sistema.

IMPORTANTE:
No se utiliza un ModelForm genérico con fields="__all__"
porque podría exponer accidentalmente campos sensibles como:

- password
- is_superuser
- user_permissions
- groups

Además, la creación de usuarios debe utilizar hashing seguro
de contraseñas mediante UserCreationForm.

Arquitectura:

- UserCreateForm:
    Creación segura de usuarios usando hashing automático.

- UserUpdateForm:
    Edición controlada de datos públicos/operacionales del usuario.
    NO permite modificar contraseña directamente.

La gestión de permisos administrativos debe realizarse
en formularios separados y controlados explícitamente.
"""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class UserCreateForm(UserCreationForm):
    """
    Formulario de creación de usuarios.

    Usa UserCreationForm porque:
    - aplica validaciones de contraseña
    - genera hash automáticamente
    - evita almacenar passwords planos
    - integra validaciones nativas Django

    El renderizado visual se controla manualmente
    mediante templates Bootstrap 5.
    """

    class Meta:
        model = User

        # Campos seguros para exposición pública/controlada.
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
        ]

        labels = {
            "username": "Nombre de usuario",
            "email": "Correo electrónico",
            "first_name": "Nombre",
            "last_name": "Apellido",
            "is_active": "Usuario activo",
        }

        widgets = {
            "username": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: jperez",
                "autocomplete": "off",
            }),

            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: usuario@empresa.cl",
                "autocomplete": "off",
            }),

            "first_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nombre",
            }),

            "last_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Apellido",
            }),

            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def __init__(self, *args, **kwargs):
        """
        Bootstrap manual para password1/password2.

        UserCreationForm crea estos campos internamente,
        por lo que debemos estilarlos aquí.
        """
        super().__init__(*args, **kwargs)

        self.fields["password1"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "Contraseña",
            "autocomplete": "new-password",
        })

        self.fields["password2"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "Confirmar contraseña",
            "autocomplete": "new-password",
        })

    def clean_username(self):
        """
        Normaliza username.

        - trim espacios
        - lowercase para consistencia institucional
        """
        username = self.cleaned_data.get("username")

        if not username:
            return username

        username = username.strip().lower()

        if not username:
            raise forms.ValidationError(
                "El nombre de usuario no puede estar vacío."
            )

        return username

    def clean_email(self):
        """
        Normaliza email.

        - trim
        - lowercase
        """
        email = self.cleaned_data.get("email")

        if not email:
            return email

        return email.strip().lower()


class UserUpdateForm(forms.ModelForm):
    """
    Formulario de edición de usuarios.

    IMPORTANTE:
    Este formulario NO permite modificar contraseña.

    La contraseña debe gestionarse mediante:
    - PasswordChangeForm
    - SetPasswordForm
    - flujos dedicados de recuperación/cambio

    Esto evita:
    - almacenamiento incorrecto
    - bypass de hashing
    - cambios inseguros
    """

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
        ]

        labels = {
            "username": "Nombre de usuario",
            "email": "Correo electrónico",
            "first_name": "Nombre",
            "last_name": "Apellido",
            "is_active": "Usuario activo",
        }

        widgets = {
            "username": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: jperez",
                "autocomplete": "off",
            }),

            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: usuario@empresa.cl",
                "autocomplete": "off",
            }),

            "first_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nombre",
            }),

            "last_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Apellido",
            }),

            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def clean_username(self):
        """
        Normaliza username.
        """
        username = self.cleaned_data.get("username")

        if not username:
            return username

        username = username.strip().lower()

        if not username:
            raise forms.ValidationError(
                "El nombre de usuario no puede estar vacío."
            )

        return username

    def clean_email(self):
        """
        Normaliza email.
        """
        email = self.cleaned_data.get("email")

        if not email:
            return email

        return email.strip().lower()

    def clean(self):
        """
        Validaciones cruzadas del formulario.

        Actualmente:
        - si el usuario está activo, debe tener email

        Este tipo de reglas pueden ampliarse según
        políticas institucionales.
        """
        cleaned_data = super().clean()

        is_active = cleaned_data.get("is_active")
        email = cleaned_data.get("email")

        if is_active and not email:
            self.add_error(
                "email",
                "Un usuario activo debe tener correo electrónico.",
            )

        return cleaned_data