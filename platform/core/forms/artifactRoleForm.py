import re
from django import forms
from core.models import ArtifactRole


class ArtifactRoleForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = ArtifactRole
        fields = [
            "name",
            "description",
        ]

        labels = {
            "name": "Name",
            "description": "Description",
        }

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre del rol asociado al Artifact. Ejemplo: Owner, Maintainer, Developer, Operator."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del rol, su propósito y alcance dentro del gobierno o mantenimiento del Artifact.", "rows": 4}),
        }


    def clean_name(self):
        name = self.cleaned_data.get("name")
        if name:
            name = name.strip()
            if not name:
                raise forms.ValidationError("El name no puede estar vacío.")
        return name

