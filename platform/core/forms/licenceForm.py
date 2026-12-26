import re
from django import forms
from core.models import Licence


class LicenceForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = Licence
        fields = [
            "code",
            "name",
            "description",
            "url",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "url": "Url",
        }

        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único de la licencia. Debe ser estable y utilizado para lógica interna. Ejemplo: CC-BY-4.0, CC0, INTERNAL, CONFIDENTIAL."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible de la licencia para mostrar en la interfaz. Ejemplo: Creative Commons Attribution 4.0."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción de la licencia, incluyendo restricciones, permisos y condiciones de uso.", "rows": 4}),
            "url": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enlace a la documentación oficial de la licencia. Útil para referencia legal o detalles completos."}),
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

