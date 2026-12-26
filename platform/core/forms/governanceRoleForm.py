import re
from django import forms
from core.models import GovernanceRole


class GovernanceRoleForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = GovernanceRole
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
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único del rol de gobernanza. Debe ser estable y usado para lógica interna. Ejemplo: DATA_OWNER, DATA_STEWARD, CUSTODIAN."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible del rol de gobernanza. Ejemplo: Data Owner, Data Steward, Data Custodian."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del rol de gobernanza, incluyendo responsabilidades, alcance y expectativas dentro del modelo de gobierno de datos.", "rows": 4}),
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

