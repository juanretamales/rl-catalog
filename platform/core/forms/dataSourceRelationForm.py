import re
from django import forms
from core.models import DataSourceRelation


class DataSourceRelationForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceRelation
        fields = [
            "from_datasource",
            "to_datasource",
            "from_structure",
            "to_structure",
            "relation_type",
            "lineage_type",
            "lineage_confidence",
            "label",
            "created_by",
            "updated_by",
        ]

        labels = {
            "from_datasource": "From datasource",
            "to_datasource": "To datasource",
            "from_structure": "From structure",
            "to_structure": "To structure",
            "relation_type": "Relation type",
            "lineage_type": "Lineage type",
            "lineage_confidence": "Lineage confidence",
            "label": "Label",
            "created_by": "Created by",
            "updated_by": "Updated by",
        }

        widgets = {
            "from_datasource": forms.Select(attrs={"class": "form-select"}),
            "to_datasource": forms.Select(attrs={"class": "form-select"}),
            "from_structure": forms.Select(attrs={"class": "form-select"}),
            "to_structure": forms.Select(attrs={"class": "form-select"}),
            "relation_type": forms.Select(attrs={"class": "form-select"}),
            "lineage_type": forms.Select(attrs={"class": "form-select"}),
            "lineage_confidence": forms.Select(attrs={"class": "form-select"}),
            "label": forms.TextInput(attrs={"class": "form-control", "placeholder": "Etiqueta opcional en lenguaje natural para describir la relación. Ejemplo: 'Carga diaria desde CRM', 'Transformación mensual', 'Consumo parcial de clientes'."}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "updated_by": forms.Select(attrs={"class": "form-select"}),
        }

    pass
