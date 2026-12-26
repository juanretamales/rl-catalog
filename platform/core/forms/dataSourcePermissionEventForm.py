import re
from django import forms
from core.models import DataSourcePermissionEvent


class DataSourcePermissionEventForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourcePermissionEvent
        fields = [
            "grant",
            "event_type",
            "actor",
            "timestamp",
            "prev_status",
            "new_status",
            "prev_valid_until",
            "new_valid_until",
            "reason",
            "evidence_attachment",
        ]

        labels = {
            "grant": "Grant",
            "event_type": "Event type",
            "actor": "Actor",
            "timestamp": "Timestamp",
            "prev_status": "Prev status",
            "new_status": "New status",
            "prev_valid_until": "Prev valid until",
            "new_valid_until": "New valid until",
            "reason": "Reason",
            "evidence_attachment": "Evidence attachment",
        }

        widgets = {
            "grant": forms.Select(attrs={"class": "form-select"}),
            "event_type": forms.Select(attrs={"class": "form-select"}),
            "actor": forms.Select(attrs={"class": "form-select"}),
            "timestamp": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "prev_status": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: Prev_Status"}),
            "new_status": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: New_Status"}),
            "prev_valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "new_valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "placeholder": "Ingrese reason", "rows": 4}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

    pass
