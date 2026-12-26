import re
from django import forms
from core.models import DataSourceAccessEvent


class DataSourceAccessEventForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceAccessEvent
        fields = [
            "datasource",
            "user",
            "action",
            "result",
            "timestamp",
            "ip_address",
            "user_agent",
            "permission_grant",
            "metadata",
        ]

        labels = {
            "datasource": "Datasource",
            "user": "User",
            "action": "Action",
            "result": "Result",
            "timestamp": "Timestamp",
            "ip_address": "Ip address",
            "user_agent": "User agent",
            "permission_grant": "Permission grant",
            "metadata": "Metadata",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "user": forms.Select(attrs={"class": "form-select"}),
            "action": forms.Select(attrs={"class": "form-select"}),
            "result": forms.Select(attrs={"class": "form-select"}),
            "timestamp": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "ip_address": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: Ip_Address"}),
            "user_agent": forms.Textarea(attrs={"class": "form-control", "placeholder": "Ingrese user agent", "rows": 4}),
            "permission_grant": forms.Select(attrs={"class": "form-select"}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": "Información adicional del evento (ej: endpoint, payload, etc.)"}),
        }

    pass
