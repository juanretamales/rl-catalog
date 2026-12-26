import re
from django import forms
from core.models import DataSourcePermissionGrant


class DataSourcePermissionGrantForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourcePermissionGrant
        fields = [
            "datasource",
            "subject_user",
            "subject_group",
            "permission",
            "status",
            "valid_from",
            "valid_until",
            "granted_by",
            "granted_at",
            "changed_by",
            "revoked_by",
            "revoked_at",
            "expired_at",
            "reason",
            "evidence_attachment",
        ]

        labels = {
            "datasource": "Datasource",
            "subject_user": "User",
            "subject_group": "Access Group",
            "permission": "Permission",
            "status": "Status",
            "valid_from": "Valid from",
            "valid_until": "Valid until",
            "granted_by": "Granted by",
            "granted_at": "Granted at",
            "changed_by": "Changed by",
            "revoked_by": "Revoked by",
            "revoked_at": "Revoked at",
            "expired_at": "Expired at",
            "reason": "Reason",
            "evidence_attachment": "Evidence attachment",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "subject_user": forms.Select(attrs={"class": "form-select"}),
            "subject_group": forms.Select(attrs={"class": "form-select"}),
            "permission": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "valid_from": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "granted_by": forms.Select(attrs={"class": "form-select"}),
            "granted_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "changed_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "expired_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "placeholder": "Motivo de la concesión, modificación, expiración o revocación del permiso. Sirve para auditoría y contexto histórico.", "rows": 4}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != DataSourcePermissionGrant.Status.DELETED
            ]
    pass

class DataSourcePermissionGrantPanelForm(forms.ModelForm):
    """
    Formulario para el Panel de Administración (Gobernanza de Permisos de DataSource).
    Omite campos que se infieren del contexto (datasource, status, granted_by, etc.)
    y campos de revocación.
    """
    class Meta:
        model = DataSourcePermissionGrant
        fields = [
            "subject_user",
            "subject_group",
            "permission",
            "valid_from",
            "valid_until",
            "reason",
            "evidence_attachment",
        ]
        labels = {
            "subject_user": "Usuario",
            "subject_group": "Grupo de Acceso",
            "permission": "Permiso",
            "valid_from": "Vigente desde",
            "valid_until": "Vigente hasta",
            "reason": "Motivo/Contexto",
            "evidence_attachment": "Evidencia (Adjunto)",
        }
        widgets = {
            "subject_user": forms.Select(attrs={"class": "form-select"}),
            "subject_group": forms.Select(attrs={"class": "form-select"}),
            "permission": forms.Select(attrs={"class": "form-select"}),
            "valid_from": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        subject_user = cleaned_data.get("subject_user")
        subject_group = cleaned_data.get("subject_group")

        if subject_user and subject_group:
            raise forms.ValidationError("Debe especificar un Usuario o un Grupo, pero no ambos.")
import re
from django import forms
from core.models import DataSourcePermissionGrant


class DataSourcePermissionGrantForm(forms.ModelForm):
    """
    Formulario generado automáticamente enfocado en validación backend.
    """
    class Meta:
        model = DataSourcePermissionGrant
        fields = [
            "datasource",
            "subject_user",
            "subject_group",
            "permission",
            "status",
            "valid_from",
            "valid_until",
            "granted_by",
            "granted_at",
            "changed_by",
            "revoked_by",
            "revoked_at",
            "expired_at",
            "reason",
            "evidence_attachment",
        ]

        labels = {
            "datasource": "Datasource",
            "subject_user": "User",
            "subject_group": "Access Group",
            "permission": "Permission",
            "status": "Status",
            "valid_from": "Valid from",
            "valid_until": "Valid until",
            "granted_by": "Granted by",
            "granted_at": "Granted at",
            "changed_by": "Changed by",
            "revoked_by": "Revoked by",
            "revoked_at": "Revoked at",
            "expired_at": "Expired at",
            "reason": "Reason",
            "evidence_attachment": "Evidence attachment",
        }

        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "subject_user": forms.Select(attrs={"class": "form-select"}),
            "subject_group": forms.Select(attrs={"class": "form-select"}),
            "permission": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "valid_from": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "granted_by": forms.Select(attrs={"class": "form-select"}),
            "granted_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "changed_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_by": forms.Select(attrs={"class": "form-select"}),
            "revoked_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "expired_at": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "placeholder": "Motivo de la concesión, modificación, expiración o revocación del permiso. Sirve para auditoría y contexto histórico.", "rows": 4}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if 'status' in self.fields:
            self.fields['status'].choices = [
                choice for choice in self.fields['status'].choices
                if choice[0] != DataSourcePermissionGrant.Status.DELETED
            ]
    pass

class DataSourcePermissionGrantPanelForm(forms.ModelForm):
    """
    Formulario para el Panel de Administración (Gobernanza de Permisos de DataSource).
    Omite campos que se infieren del contexto (datasource, status, granted_by, etc.)
    y campos de revocación.
    """
    class Meta:
        model = DataSourcePermissionGrant
        fields = [
            "subject_user",
            "subject_group",
            "permission",
            "valid_from",
            "valid_until",
            "reason",
            "evidence_attachment",
        ]
        labels = {
            "subject_user": "Usuario",
            "subject_group": "Grupo de Acceso",
            "permission": "Permiso",
            "valid_from": "Vigente desde",
            "valid_until": "Vigente hasta",
            "reason": "Motivo/Contexto",
            "evidence_attachment": "Evidencia (Adjunto)",
        }
        widgets = {
            "subject_user": forms.Select(attrs={"class": "form-select"}),
            "subject_group": forms.Select(attrs={"class": "form-select"}),
            "permission": forms.Select(attrs={"class": "form-select"}),
            "valid_from": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "evidence_attachment": forms.Select(attrs={"class": "form-select"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        subject_user = cleaned_data.get("subject_user")
        subject_group = cleaned_data.get("subject_group")

        if subject_user and subject_group:
            raise forms.ValidationError("Debe especificar un Usuario o un Grupo, pero no ambos.")
        if not subject_user and not subject_group:
            raise forms.ValidationError("Debe especificar un Usuario o un Grupo.")

        valid_from = cleaned_data.get("valid_from")
        valid_until = cleaned_data.get("valid_until")

        if valid_until and valid_from and valid_until < valid_from:
            self.add_error("valid_until", "La fecha de fin no puede ser anterior a la fecha de inicio.")

        return cleaned_data

class DataSourcePermissionGrantEditPanelForm(DataSourcePermissionGrantPanelForm):
    """
    Formulario para editar permisos activos desde el Panel.
    Bloquea el sujeto (usuario/grupo) y el nivel de permiso por trazabilidad histórica.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'subject_user' in self.fields:
            self.fields['subject_user'].disabled = True
        if 'subject_group' in self.fields:
            self.fields['subject_group'].disabled = True
        if 'permission' in self.fields:
            self.fields['permission'].disabled = True
