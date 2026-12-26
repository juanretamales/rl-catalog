import re
from django import forms
from core.models import GlossaryTerm


class GlossaryTermForm(forms.ModelForm):
    """
    Formulario para creación y edición de términos de glosario.

    Actúa como capa de validación, binding y normalización para vistas HTML.
    El renderizado visual se controla manualmente en templates Bootstrap 5.
    """

    class Meta:
        model = GlossaryTerm
        fields = [
            "parent",
            "name",
            "code",
            "definition",
            "status",
        ]

        labels = {
            "parent": "Término padre",
            "name": "Nombre del término",
            "code": "Código",
            "definition": "Definición formal",
            "status": "Estado",
        }

        widgets = {
            "parent": forms.Select(attrs={
                "class": "form-select",
            }),
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: Cliente Activo",
            }),
            "code": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Dejar en blanco para autogenerar",
            }),
            "definition": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe el significado formal del concepto",
                "rows": 4,
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
        }

    def __init__(self, *args, **kwargs):
        glossary = kwargs.pop("glossary", None)
        super().__init__(*args, **kwargs)

        self.fields["parent"].empty_label = "-- Sin término padre (raíz) --"

        if glossary:
            qs = glossary.terms.exclude(
                status=GlossaryTerm.Status.DELETED,
            ).order_by("name")

            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)

            self.fields["parent"].queryset = qs
        else:
            self.fields["parent"].queryset = GlossaryTerm.objects.none()

        self.fields["status"].choices = [
            choice
            for choice in self.fields["status"].choices
            if choice[0] != GlossaryTerm.Status.DELETED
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

        parent = cleaned_data.get("parent")
        status = cleaned_data.get("status")

        if status == GlossaryTerm.Status.ACTIVE and parent:
            if parent.status in [
                GlossaryTerm.Status.DRAFT,
                GlossaryTerm.Status.INACTIVE,
            ]:
                self.add_error(
                    "parent",
                    "Un término activo no puede tener un padre en estado Borrador o Inactivo.",
                )

        if parent and self.instance and self.instance.pk:
            current_parent = parent

            while current_parent:
                if current_parent.pk == self.instance.pk:
                    self.add_error(
                        "parent",
                        "Un término no puede ser descendiente de sí mismo.",
                    )
                    break

                current_parent = current_parent.parent

        return cleaned_data