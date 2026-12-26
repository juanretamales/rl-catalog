import re
from django import forms
from core.models import Classification


class ClassificationForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = Classification
        fields = [
            "code",
            "name",
            "description",
            "is_multivalue",
            "is_public",
            "sort_order",
            "metadata",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "is_multivalue": "Is multivalue",
            "is_public": "Is public",
            "sort_order": "Sort order",
            "metadata": "Metadata",
        }

        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único de la clasificación. Debe ser estable y útil para lógica interna, integraciones o validaciones. Ejemplo: SENSITIVITY, QUALITY, MATURITY."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible de la clasificación para mostrar en la interfaz. Ejemplo: Sensibilidad, Calidad, Madurez."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del propósito de esta clasificación, su significado y cómo debe utilizarse dentro del catálogo.", "rows": 4}),
            "is_multivalue": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_public": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": "Metadata adicional opcional para UI o lógica complementaria, como colores, íconos, configuraciones visuales, etc."}),
        }



    def clean_code(self):
        code = self.cleaned_data.get("code")
        if not code:
            return code
        code = code.strip().upper()
        if not re.match(r"^[A-Z0-9_]+$", code):
            raise forms.ValidationError("Solo puede contener letras mayúsculas, números y guion bajo.")
        return code


    def clean_name(self):
        name = self.cleaned_data.get("name")
        if name:
            name = name.strip()
            if not name:
                raise forms.ValidationError("El name no puede estar vacío.")
        return name

