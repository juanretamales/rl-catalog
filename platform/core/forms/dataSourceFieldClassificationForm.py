from django import forms
from core.models import DataSourceFieldClassification


class DataSourceFieldClassificationForm(forms.ModelForm):
    """
    Formulario enfocado en validación backend.
    """
    class Meta:
        model = DataSourceFieldClassification
        fields = [
            "field",
            "option",
            "created_by",
        ]

        labels = {
            "field": "Campo",
            "option": "Clasificación",
            "created_by": "Creado por",
        }

        widgets = {
            "field": forms.Select(attrs={"class": "form-select"}),
            "option": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
        }

    pass
