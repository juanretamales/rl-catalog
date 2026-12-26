import re
from django import forms
from core.models.accessGrant import AccessGrant
from core.models.publicShareLink import PublicShareLink

class AccessGrantForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = AccessGrant
        fields = [
            "target_type",
            "target_id",
            "subject_type",
            "subject_id",
            "access_level",
            "is_active",
            "expires_at",
            "granted_by",
            "revoked_at",
            "revoked_by",
            "reason",
        ]

        labels = {
            "target_type": "Target type",
            "target_id": "Target id",
            "subject_type": "Subject type",
            "subject_id": "Subject id",
            "access_level": "Access level",
            "is_active": "Is active",
            "expires_at": "Expires at",
            "granted_by": "Granted by",
            "revoked_at": "Revoked at",
            "revoked_by": "Revoked by",
            "reason": "Reason",
        }

        widgets = {
            "target_type": forms.Select(attrs={"class": "form-select"}),
            "target_id": forms.NumberInput(attrs={"class": "form-control"}),
            "subject_type": forms.Select(attrs={"class": "form-select"}),
            "subject_id": forms.NumberInput(attrs={"class": "form-control"}),
            "access_level": forms.Select(attrs={"class": "form-select"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "expires_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "granted_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "revoked_by": forms.Select(attrs={"class": "form-select"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "placeholder": "Motivo o justificación del acceso otorgado. Útil para trazabilidad, auditoría o aprobaciones.", "rows": 4}),
        }

