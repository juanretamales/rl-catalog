import re
from django import forms
from core.models import DataSourceField, DataSourceStructure


class DataSourceStructureForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceStructure
        fields = [
            "datasource",
            "parent",
            "kind",
            "name",
            "display_name",
            "description",
            "path",
            "metadata",
            "sort_order",
            "status",
            "created_by",
            "updated_by",
        ]

        labels = {
            "datasource": "Datasource",
            "parent": "Parent",
            "kind": "Kind",
            "name": "Name",
            "display_name": "Display name",
            "description": "Description",
            "path": "Path",
            "metadata": "Metadata",
            "sort_order": "Sort order",
            "status": "Status",
            "created_by": "Created by",
            "updated_by": "Updated by",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "parent": forms.Select(attrs={"class": "form-select"}),
            "kind": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre técnico o funcional de la estructura interna. Ejemplo: clientes, ventas_mensuales, /api/v1/customers, Hoja1."}),
            "display_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible para mostrar en la interfaz, si se quiere diferenciar del nombre técnico."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción opcional de la estructura técnica, su propósito o contenido.", "rows": 4}),
            "path": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ruta lógica o técnica de la estructura dentro del DataSource. Ejemplo: public.clientes, workbook/Hoja1, /api/v1/customers."}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": "Metadatos técnicos específicos de esta estructura interna. Ejemplo: esquema, owner técnico, método HTTP, cantidad de campos, etc."}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "updated_by": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != DataSourceStructure.Status.DELETED
            ]
        if 'parent' in self.fields:
            self.fields['parent'].empty_label = '-- Seleccione un parent --'
            qs = DataSourceStructure.objects.all()
            if hasattr(self.instance, 'pk') and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)

            qs = qs.exclude(status=DataSourceStructure.Status.DELETED)

            self.fields['parent'].queryset = qs


    def clean_name(self):
        name = self.cleaned_data.get("name")
        if name:
            name = name.strip()
            if not name:
                raise forms.ValidationError("El name no puede estar vacío.")
        return name


    def clean_display_name(self):
        display_name = self.cleaned_data.get("display_name")
        if display_name:
            display_name = display_name.strip()
            if not display_name:
                raise forms.ValidationError("El display_name no puede estar vacío.")
        return display_name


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


class DataSourceStructureEditForm(forms.ModelForm):
    """Formulario de administración para editar nombre visible y descripción de catálogo de una estructura."""

    class Meta:
        model = DataSourceStructure
        fields = ["display_name", "description"]
        labels = {
            "display_name": "Nombre visible",
            "description": "Descripción de catálogo",
        }
        widgets = {
            "display_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Nombre visible para mostrar en el catálogo",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Descripción funcional o de negocio (no sobrescribe el comentario de origen).",
                }
            ),
        }

    def clean_display_name(self):
        display_name = self.cleaned_data.get("display_name")
        return display_name.strip() if display_name else ""

    def clean_description(self):
        description = self.cleaned_data.get("description")
        return description.strip() if description else ""


class DataSourceFieldEditForm(forms.ModelForm):
    """Formulario de administración para editar nombre visible y descripción de catálogo de un campo."""

    class Meta:
        model = DataSourceField
        fields = ["display_name", "description"]
        labels = {
            "display_name": "Nombre visible",
            "description": "Descripción de catálogo",
        }
        widgets = {
            "display_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Nombre visible del campo",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Descripción funcional o de negocio del campo.",
                }
            ),
        }

    def clean_display_name(self):
        display_name = self.cleaned_data.get("display_name")
        return display_name.strip() if display_name else ""

    def clean_description(self):
        description = self.cleaned_data.get("description")
        return description.strip() if description else ""

