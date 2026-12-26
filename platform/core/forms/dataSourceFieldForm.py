import re
from django import forms
from core.models import DataSourceField


class DataSourceFieldForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourceField
        fields = [
            "structure",
            "name",
            "display_name",
            "description",
            "data_type",
            "is_nullable",
            "is_primary_key",
            "is_foreign_key",
            "sort_order",
            "metadata",
            "status",
            "created_by",
            "updated_by",
        ]

        labels = {
            "structure": "Structure",
            "name": "Name",
            "display_name": "Display name",
            "description": "Description",
            "data_type": "Data type",
            "is_nullable": "Is nullable",
            "is_primary_key": "Is primary key",
            "is_foreign_key": "Is foreign key",
            "sort_order": "Sort order",
            "metadata": "Metadata",
            "status": "Status",
            "created_by": "Created by",
            "updated_by": "Updated by",
        }

        widgets = {
            "structure": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre técnico del campo (ej: customer_id, fecha_venta, total_amount)."}),
            "display_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre legible del campo para mostrar en UI."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del campo, su significado y uso.", "rows": 4}),
            "data_type": forms.Select(attrs={"class": "form-select"}),
            "is_nullable": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_primary_key": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_foreign_key": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
            "metadata": forms.TextInput(attrs={"class": "form-control", "placeholder": "Metadatos adicionales del campo. Ejemplo: longitud, precisión, constraints, valores permitidos, etc."}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "updated_by": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != DataSourceField.Status.DELETED
            ]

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

