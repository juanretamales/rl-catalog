import re
from django import forms
from core.models import Artifact


class ArtifactForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = Artifact
        fields = [
            "name",
            "description",
            "git_url",
            "owner",
            "engine",
            "schedule",
            "status",
            "artifact_type",
            "created_by",
            "updated_by",
            "inputs",
            "outputs",
        ]

        labels = {
            "name": "Name",
            "description": "Description",
            "git_url": "Git url",
            "owner": "Owner",
            "engine": "Engine",
            "schedule": "Schedule",
            "status": "Status",
            "artifact_type": "Artifact type",
            "created_by": "Created by",
            "updated_by": "Updated by",
            "inputs": "Inputs",
            "outputs": "Outputs",
        }

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre principal del Artifact. Debe identificar claramente el proceso o componente operativo."}),
            "description": forms.Textarea(attrs={"class": "form-control", "placeholder": "Descripción del Artifact, incluyendo su propósito, comportamiento, flujo de datos y contexto técnico o funcional.", "rows": 4}),
            "git_url": forms.TextInput(attrs={"class": "form-control", "placeholder": "URL del repositorio o ubicación del código fuente asociado al Artifact. Útil para trazabilidad técnica y mantenimiento."}),
            "owner": forms.Select(attrs={"class": "form-select"}),
            "engine": forms.TextInput(attrs={"class": "form-control", "placeholder": "Motor, framework o tecnología principal utilizada por el Artifact. Ejemplo: Prefect, Airflow, Python, dbt, SQL, Bash."}),
            "schedule": forms.TextInput(attrs={"class": "form-control", "placeholder": "Expresión o descripción de la frecuencia de ejecución del Artifact. Ejemplo: '0 8 * * *', 'cada 30 minutos', 'manual'."}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "artifact_type": forms.Select(attrs={"class": "form-select"}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
            "updated_by": forms.Select(attrs={"class": "form-select"}),
            "inputs": forms.SelectMultiple(attrs={"class": "form-select", "size": 4}),
            "outputs": forms.SelectMultiple(attrs={"class": "form-select", "size": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != Artifact.Status.DELETED
            ]

    def clean_name(self):
        name = self.cleaned_data.get("name")
        if name:
            name = name.strip()
            if not name:
                raise forms.ValidationError("El name no puede estar vacío.")
        return name

