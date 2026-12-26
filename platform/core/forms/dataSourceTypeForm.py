import re
from django import forms
from core.models import DataSourceType


class DataSourceTypeForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceType
        fields = [
            "parent",
            "code",
            "name",
            "description",
            "json_schema",
            "version",
            "icon",
            "sort_order",
            "is_active",
        ]

        labels = {
            "parent": "Parent",
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "json_schema": "Json schema",
            "version": "Version",
            "icon": "Icon",
            "sort_order": "Sort order",
            "is_active": "Is active",
        }

        widgets = {
            "parent": forms.Select(attrs={"class": "form-select"}),
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único, estable y legible del tipo de DataSource. Se recomienda usar minúsculas y guiones. Ejemplos: database, schema, table, column, api, endpoint, dashboard."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre visible del tipo de DataSource. Ejemplos: Base de datos, Esquema, Tabla, Columna, API, Endpoint."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del tipo de DataSource, su significado y cuándo debe utilizarse.", "rows": 4}),
            "json_schema": forms.TextInput(attrs={"class": "form-control", "placeholder": "Esquema JSON utilizado para validar el campo metadata de los DataSources que pertenezcan a este tipo. Permite definir estructura, campos requeridos y restricciones específicas."}),
            "version": forms.TextInput(attrs={"class": "form-control", "placeholder": "Versión del esquema o definición de este tipo de DataSource. Útil para evolución controlada de metadata o compatibilidad futura. Ejemplo: 1.0.0."}),
            "icon": forms.Textarea(attrs={"class": "form-control", "placeholder": "Icono representativo del tipo de DataSource. Puede ser un nombre de icono Bootstrap, SVG o referencia interpretada por el frontend. Ejemplos: bi-database, bi-table, bi-filetype-csv, bi-diagram-3.", "rows": 4}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'parent' in self.fields:
            self.fields['parent'].empty_label = '-- Seleccione un parent --'
            qs = DataSourceType.objects.all()
            if hasattr(self.instance, 'pk') and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)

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

