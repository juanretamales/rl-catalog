import re
from django import forms
from core.models import VisibilityLevel


class VisibilityLevelForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = VisibilityLevel
        fields = [
            "code",
            "name",
            "description",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
        }

        widgets = {
            "code": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible del nivel de visibilidad para mostrar en la interfaz. Ejemplo: Público, Interno, Restringido."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción detallada del nivel de visibilidad, incluyendo criterios de acceso, restricciones y casos de uso.", "rows": 4}),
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

