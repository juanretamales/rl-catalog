import re
from django import forms
from core.models import DataSourceContribution


class DataSourceContributionForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceContribution
        fields = [
            "datasource",
            "user",
            "role",
            "contributed_at",
            "reference_url",
            "note",
            "created_by",
            "created_at",
        ]

        labels = {
            "datasource": "Datasource",
            "user": "User",
            "role": "Role",
            "contributed_at": "Contributed at",
            "reference_url": "Reference url",
            "note": "Note",
            "created_by": "Created by",
            "created_at": "Created at",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "user": forms.Select(attrs={"class": "form-select"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "contributed_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reference_url": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enlace opcional a una evidencia o fuente de la contribución, como un PR, commit, documento, ticket o repositorio."}),
            "note": forms.Textarea(attrs={"class": "form-control", "placeholder": "Nota adicional sobre la contribución, para entregar contexto o detalles relevantes.", "rows": 4}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "created_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
        }

    pass
