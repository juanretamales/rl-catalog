import re
from django import forms
from core.models import Glossary


class GlossaryForm(forms.ModelForm):
    """
    Formulario para creación y edición de glosarios.

    Actúa como capa de validación, binding y normalización para vistas HTML.
    El renderizado visual se controla manualmente en templates Bootstrap 5.
    """

    class Meta:
        model = Glossary
        fields = [
            "name",
            "code",
            "description",
            "domains",
            "organizations",
            "owner",
            "status",
            "visibility_level",
        ]

        labels = {
            "name": "Nombre del glosario",
            "code": "Código",
            "description": "Descripción",
            "domains": "Dominios",
            "organizations": "Organizaciones",
            "owner": "Responsable",
            "status": "Estado",
            "visibility_level": "Nivel de visibilidad",
        }

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: Glosario Electoral",
            }),
            "code": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: GLOS_ELEC",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe el propósito del glosario",
                "rows": 4,
            }),
            "domains": forms.SelectMultiple(attrs={
                "class": "form-select",
                "size": 4,
            }),
            "organizations": forms.SelectMultiple(attrs={
                "class": "form-select",
                "size": 4,
            }),
            "owner": forms.Select(attrs={
                "class": "form-select",
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
            "visibility_level": forms.Select(attrs={
                "class": "form-select",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Evita que el usuario seleccione DELETED manualmente desde el formulario.
        self.fields["status"].choices = [
            choice
            for choice in self.fields["status"].choices
            if choice[0] != Glossary.Status.DELETED
        ]

    def clean_name(self):
        name = self.cleaned_data.get("name")

        if name:
            name = name.strip()

        return name

    def clean_code(self):
        code = self.cleaned_data.get("code")

        if not code:
            return code

        code = code.strip().upper()

        if not re.match(r"^[A-Z0-9_]+$", code):
            raise forms.ValidationError(
                "El código solo puede contener letras mayúsculas, números y guion bajo."
            )

        return code

    def clean(self):
        cleaned_data = super().clean()

        status = cleaned_data.get("status")
        visibility_level = cleaned_data.get("visibility_level")

        if status == Glossary.Status.ACTIVE and not visibility_level:
            self.add_error(
                "visibility_level",
                "Un glosario activo requiere un nivel de visibilidad asignado.",
            )

        return cleaned_data