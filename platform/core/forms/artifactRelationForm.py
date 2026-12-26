import re
from django import forms
from core.models import ArtifactRelation


class ArtifactRelationForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = ArtifactRelation
        fields = [
            "from_datasource",
            "to_datasource",
            "relation_type",
            "lineage_type",
            "lineage_confidence",
            "label",
            "artifact",
            "created_by",
            "updated_by",
        ]

        labels = {
            "from_datasource": "From datasource",
            "to_datasource": "To datasource",
            "relation_type": "Relation type",
            "lineage_type": "Lineage type",
            "lineage_confidence": "Lineage confidence",
            "label": "Label",
            "artifact": "Artifact",
            "created_by": "Created by",
            "updated_by": "Updated by",
        }

        widgets = {
            "from_datasource": forms.Select(attrs={"class": "form-select"}),
            "to_datasource": forms.Select(attrs={"class": "form-select"}),
            "relation_type": forms.Select(attrs={"class": "form-select"}),
            "lineage_type": forms.Select(attrs={"class": "form-select"}),
            "lineage_confidence": forms.Select(attrs={"class": "form-select"}),
            "label": forms.TextInput(attrs={"class": "form-control", "placeholder": "Etiqueta opcional en lenguaje natural para describir la relación. Ejemplo: 'Carga incremental diaria', 'Agregación mensual', 'Cruce con tabla maestra'."}),
            "artifact": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "updated_by": forms.Select(attrs={"class": "form-select"}),
        }

    pass
