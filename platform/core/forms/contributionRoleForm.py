import re
from django import forms
from core.models import ContributionRole


class ContributionRoleForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = ContributionRole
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
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único del rol de contribución. Ejemplo: AUTHOR, MAINTAINER, REVIEWER, AUDITOR."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible del rol de contribución. Ejemplo: Author, Maintainer, Reviewer."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del rol de contribución, incluyendo tipo de participación y alcance dentro del ciclo de vida del DataSource.", "rows": 4}),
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

