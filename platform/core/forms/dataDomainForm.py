import re
from django import forms
from core.models import DataDomain


class DataDomainForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataDomain
        fields = [
            "code",
            "name",
            "description",
            "icon",
            "parent",
            "status",
            "is_public",
            "sort_order",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "icon": "Icon",
            "parent": "Parent",
            "status": "Status",
            "is_public": "Is public",
            "sort_order": "Sort order",
        }

        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único del dominio. Debe ser corto, estable y no cambiar en el tiempo. Se utiliza para integraciones, referencias internas y automatizaciones. Ejemplo: FIN, HR, IT."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible del dominio para mostrar en la interfaz. Ejemplo: Finanzas, Recursos Humanos, Tecnología."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del alcance del dominio. Debe indicar qué tipo de datos agrupa, qué procesos de negocio cubre y cuáles son sus límites.", "rows": 4}),
            "icon": forms.Textarea(attrs={"class": "form-control", "placeholder": "Icono representativo del dominio (nombre de icono, SVG o referencia). Su interpretación depende del frontend.", "rows": 4}),
            "parent": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "is_public": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != DataDomain.Status.DELETED
            ]
        if 'parent' in self.fields:
            self.fields['parent'].empty_label = '-- Seleccione un parent --'
            qs = DataDomain.objects.all()
            if hasattr(self.instance, 'pk') and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)

            qs = qs.exclude(status=DataDomain.Status.DELETED)

            self.fields['parent'].queryset = qs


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


    def clean(self):
        cleaned_data = super().clean()
        parent = cleaned_data.get("parent")
        if parent and self.instance and self.instance.pk:
            current = parent
            while current:
                if current.pk == self.instance.pk:
                    self.add_error("parent", "No puede seleccionarse un descendiente como padre.")
                    break
                current = getattr(current, 'parent', None)
        return cleaned_data

