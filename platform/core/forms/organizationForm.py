import re
from django import forms
from core.models import Organization


class OrganizationForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = Organization
        fields = [
            "code",
            "name",
            "description",
            "parent",
            "level",
            "status",
            "is_public",
            "sort_order",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "parent": "Parent",
            "level": "Level",
            "status": "Status",
            "is_public": "Is public",
            "sort_order": "Sort order",
        }

        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único de la unidad organizacional. Debe ser estable en el tiempo. Se utiliza para integraciones, permisos y lógica interna. Ejemplo: HR, IT, FIN."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible de la unidad organizacional. Ejemplo: Recursos Humanos, División de Tecnología."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción de la unidad organizacional, incluyendo su función, responsabilidades y alcance dentro de la institución.", "rows": 4}),
            "parent": forms.Select(attrs={"class": "form-select"}),
            "level": forms.NumberInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "is_public": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != Organization.Status.DELETED
            ]
        if 'parent' in self.fields:
            self.fields['parent'].empty_label = '-- Seleccione un parent --'
            qs = Organization.objects.all()
            if hasattr(self.instance, 'pk') and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)

            qs = qs.exclude(status=Organization.Status.DELETED)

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

