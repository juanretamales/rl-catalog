import re
from django import forms
from core.models.accessGrant import AccessGrant
from core.models.publicShareLink import PublicShareLink

class PublicShareLinkForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = PublicShareLink
        fields = [
            "target_type",
            "target_id",
            "is_active",
            "expires_at",
            "max_uses",
            "used_count",
            "allow_download",
            "show_metadata_only",
            "requires_password",
            "password_hash",
            "created_by",
            "revoked_at",
        ]

        labels = {
            "target_type": "Target type",
            "target_id": "Target id",
            "is_active": "Is active",
            "expires_at": "Expires at",
            "max_uses": "Max uses",
            "used_count": "Used count",
            "allow_download": "Allow download",
            "show_metadata_only": "Show metadata only",
            "requires_password": "Requires password",
            "password_hash": "Password hash",
            "created_by": "Created by",
            "revoked_at": "Revoked at",
        }

        widgets = {
            "target_type": forms.TextInput(attrs={"class": "form-control", "placeholder": "Tipo de objeto compartido (ej: DataSource, Resource, Artifact). Permite reutilizar este modelo para múltiples entidades del sistema."}),
            "target_id": forms.NumberInput(attrs={"class": "form-control"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "expires_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "max_uses": forms.NumberInput(attrs={"class": "form-control"}),
            "used_count": forms.NumberInput(attrs={"class": "form-control"}),
            "allow_download": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "show_metadata_only": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "requires_password": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "password_hash": forms.TextInput(attrs={"class": "form-control", "placeholder": "Hash de la contraseña requerida para acceder al enlace. Nunca almacenar la contraseña en texto plano."}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
        }

