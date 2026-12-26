import re
from django import forms
from core.models import Tag


class TagForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = Tag
        fields = [
            "name",
            "description",
            "metadata",
        ]

        labels = {
            "name": "Name",
            "description": "Description",
            "metadata": "Metadata",
        }

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre del tag. Debe ser corto y representativo. Ejemplo: 'etl', 'oracle', 'crm', 'legacy'."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción opcional del tag, para explicar su significado y cuándo debería utilizarse.", "rows": 4}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": """Metadata adicional opcional del tag. Puede incluir información para UI o comportamiento visual, como:
- color
- icono
- slug para URL
- grupo visual

Este campo no debe usarse para lógica crítica del sistema."""}),
        }


    def clean_name(self):
        name = self.cleaned_data.get("name")
        if name:
            name = name.strip()
            if not name:
                raise forms.ValidationError("El name no puede estar vacío.")
        return name

