import re
from django import forms
from core.models import DataSource


class DataSourceForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSource
        fields = [
            "code",
            "name",
            "description",
            "content",
            "data_source_type",
            "metadata",
            "status",
            "licence",
            "visibility_level",
            "created_by",
            "tags",
        ]

        labels = {
            "code": "Code",
            "name": "Name",
            "description": "Description",
            "content": "Content",
            "data_source_type": "Data source type",
            "metadata": "Metadata",
            "status": "Status",
            "licence": "Licence",
            "visibility_level": "Visibility level",
            "created_by": "Created by",
            "tags": "Tags",
        }

        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "Código único del datasource. Debe ser corto, estable y no cambiar en el tiempo. Se utiliza para integraciones, referencias internas y automatizaciones. Ejemplo: SYS-CAT-001, portal, DB1, API-ventas."}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre principal del DataSource."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción breve o resumida del DataSource.", "rows": 4}),
            "content": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción extendida del DataSource. Puede incluir contexto funcional, origen, estructura, cobertura, calidad, limitaciones o frecuencia de actualización.", "rows": 4}),
            "data_source_type": forms.Select(attrs={"class": "form-select"}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": "Metadatos generales del DataSource (no estructurales). Principalmente usado por plugins o integraciones para guardar información específicaEjemplo: connection info, owner técnico, config general. Para estructura interna usar DataSourceStructure y DataSourceField."}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "licence": forms.Select(attrs={"class": "form-select"}),
            "visibility_level": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "tags": forms.SelectMultiple(attrs={"class": "form-select", "size": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != DataSource.Status.DELETED
            ]
        
        if 'tags' in self.fields:
            from core.models.tag import Tag
            self.fields["tags"].queryset = Tag.objects.filter(status=Tag.Status.ACTIVE)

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

