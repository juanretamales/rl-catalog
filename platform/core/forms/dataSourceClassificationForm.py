import re
from django import forms
from core.models import DataSourceClassification


class DataSourceClassificationForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceClassification
        fields = [
            "datasource",
            "option",
            "created_by",
        ]

        labels = {
            "datasource": "Datasource",
            "option": "Option",
            "created_by": "Created by",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "option": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
        }


class DataSourceClassificationPanelForm(forms.ModelForm):
    """
    Formulario para vincular una clasificación desde el Panel.
    No requiere el campo 'datasource' ni 'created_by' ya que se asignan en la vista.
    """
    class Meta:
        model = DataSourceClassification
        fields = ["option"]

        labels = {
            "option": "Opción de clasificación",
        }

        widgets = {
            "option": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Opcionalmente se puede ordenar o agrupar opciones por Clasificación aquí si es necesario
