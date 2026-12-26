import re
from django import forms
from core.models import DataSourceDomain


class DataSourceDomainForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceDomain
        fields = [
            "datasource",
            "domain",
            "is_primary",
        ]

        labels = {
            "datasource": "Datasource",
            "domain": "Domain",
            "is_primary": "Is primary",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "domain": forms.Select(attrs={"class": "form-select"}),
            "is_primary": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    pass
