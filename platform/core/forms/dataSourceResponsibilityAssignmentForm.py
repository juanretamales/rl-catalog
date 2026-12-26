import re
from django import forms
from core.models import DataSourceResponsibilityAssignment


class DataSourceResponsibilityAssignmentForm(forms.ModelForm):
    """
    Formulario generado automticamente enfocado en validacin backend.
    """
    class Meta:
        model = DataSourceResponsibilityAssignment
        fields = [
            "datasource",
            "user",
            "role",
            "valid_from",
            "valid_until",
            "assigned_by",
            "assigned_at",
            "revoked_by",
            "revoked_at",
            "reason",
            "evidence_attachment",
        ]

        labels = {
            "datasource": "Datasource",
            "user": "User",
            "role": "Role",
            "valid_from": "Valid from",
            "valid_until": "Valid until",
            "assigned_by": "Assigned by",
            "assigned_at": "Assigned at",
            "revoked_by": "Revoked by",
            "revoked_at": "Revoked at",
            "reason": "Reason",
            "evidence_attachment": "Evidence attachment",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "user": forms.Select(attrs={"class": "form-select"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "valid_from": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "assigned_by": forms.Select(attrs={"class": "form-select"}),
            "assigned_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "revoked_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "placeholder": "Motivo o contexto de la asignacin o revocacin. Sirve para auditora, trazabilidad y comprensin histrica.", "rows": 4}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

    pass

class DataSourceResponsibilityAssignmentSiteForm(forms.ModelForm):
    """
    Formulario para el Site (Gobernanza de DataSource).
    Omite campos que se infieren del contexto (datasource, assigned_by, etc.)
    y campos de revocacin.
    """
    class Meta:
        model = DataSourceResponsibilityAssignment
        fields = [
            "user",
            "role",
            "valid_from",
            "valid_until",
            "reason",
            "evidence_attachment",
        ]
        labels = {
            "user": "Usuario",
            "role": "Rol de Gobernanza",
            "valid_from": "Vigente desde",
            "valid_until": "Vigente hasta",
            "reason": "Motivo/Contexto",
            "evidence_attachment": "Evidencia (Adjunto)",
        }
        widgets = {
            "user": forms.Select(attrs={"class": "form-select"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "valid_from": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

class DataSourceResponsibilityAssignmentEditPanelForm(DataSourceResponsibilityAssignmentSiteForm):
    """
    Formulario para editar asignaciones activas desde el Panel.
    Bloquea el usuario y el rol, ya que alterarlos destruira la inmutabilidad de la historia.
    Para cambiar un usuario o rol, se debe revocar la asignacin actual y crear una nueva.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].disabled = True
        self.fields['role'].disabled = True
