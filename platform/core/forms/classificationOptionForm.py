import re
from django import forms
from core.models import ClassificationOption


class ClassificationOptionForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = ClassificationOption
        fields = [
            "code",
            "name",
            "description",
            "sort_order",
            "metadata",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "sort_order": "Sort order",
            "metadata": "Metadata",
        }

        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único dentro de la clasificación. Debe ser estable y servir para lógica interna. Ejemplo: HAS_PERSONAL_DATA, CERTIFIED, PRODUCTIVE."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible de la opción para mostrar en la interfaz. Ejemplo: Contiene datos personales, Certificado, Productivo."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del significado de esta opción y los criterios para asignarla.", "rows": 4}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": "Metadata adicional opcional para UI o reglas complementarias, como color, ícono, prioridad visual, etc."}),
        }

    def __init__(self, *args, **kwargs):
        self.classification = kwargs.pop("classification", None)
        super().__init__(*args, **kwargs)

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

