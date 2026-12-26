import re
from django import forms
from core.models import DataSourceOrganization


class DataSourceOrganizationForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceOrganization
        fields = [
            "datasource",
            "organization",
            "relation_type",
            "is_primary",
        ]

        labels = {
            "datasource": "Datasource",
            "organization": "Organization",
            "relation_type": "Relation type",
            "is_primary": "Is primary",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "organization": forms.Select(attrs={"class": "form-select"}),
            "relation_type": forms.Select(attrs={"class": "form-select"}),
            "is_primary": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    pass
