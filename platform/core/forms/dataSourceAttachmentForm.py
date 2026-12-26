from django import forms
from core.models import DataSourceAttachment, DataSourceAttachmentVersion
from core.utils.attachment_utils import (
    create_attachment_with_initial_version,
    update_attachment_and_active_version,
)


PANEL_VERSION_STATUS_CHOICES = [
    (DataSourceAttachmentVersion.Status.ACTIVE, DataSourceAttachmentVersion.Status.ACTIVE.label),
    (DataSourceAttachmentVersion.Status.DRAFT, DataSourceAttachmentVersion.Status.DRAFT.label),
    (DataSourceAttachmentVersion.Status.OBSOLETE, DataSourceAttachmentVersion.Status.OBSOLETE.label),
]


class DataSourceAttachmentForm(forms.ModelForm):
    class Meta:
        model = DataSourceAttachment
        fields = [
            "datasource",
            "purpose",
            "title",
            "description",
            "created_by",
        ]
        labels = {
            "datasource": "Datasource",
            "purpose": "Purpose",
            "title": "Title",
            "description": "Description",
            "created_by": "Created by",
        }
        widgets = {
            "datasource": forms.Select(attrs={"class": "form-select"}),
            "purpose": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
        }

    def clean_title(self):
        title = self.cleaned_data.get("title")
        if title:
            title = title.strip()
            if not title:
                raise forms.ValidationError("El title no puede estar vacío.")
        return title


class DataSourceAttachmentPanelForm(forms.ModelForm):
    class Meta:
        model = DataSourceAttachment
        fields = ["title", "description", "purpose"]
        labels = {
            "title": "Título",
            "description": "Descripción",
            "purpose": "Propósito",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "purpose": forms.Select(attrs={"class": "form-select"}),
        }

    attachment_code = forms.SlugField(
        required=False,
        max_length=100,
        label="Código del adjunto",
        help_text="Opcional. Se genera automáticamente si se deja vacío.",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "ej. diccionario-datos"}
        ),
    )
    version_label = forms.CharField(
        required=False,
        max_length=50,
        label="Etiqueta de versión",
        help_text="Opcional. Ej: v1.0, Borrador inicial.",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "v1.0"}),
    )
    status = forms.ChoiceField(
        required=False,
        label="Estado",
        choices=PANEL_VERSION_STATUS_CHOICES,
        initial=DataSourceAttachmentVersion.Status.ACTIVE,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    file = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={"class": "form-control"}),
    )
    external_url = forms.URLField(
        required=False,
        widget=forms.URLInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ej: https://docs.example.com/diccionario",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.initial.setdefault("attachment_code", self.instance.code)
            current = self.instance.display_version
            if current:
                self.initial.setdefault("version_label", current.version_label)
                if current.status != DataSourceAttachmentVersion.Status.DELETED:
                    self.initial.setdefault("status", current.status)
                self.initial.setdefault("external_url", current.external_url)

    def _has_existing_file(self):
        return bool(
            self.instance
            and self.instance.pk
            and self.instance.display_version
            and self.instance.display_version.file
        )

    def clean_status(self):
        return self.cleaned_data.get("status") or DataSourceAttachmentVersion.Status.ACTIVE

    def clean(self):
        cleaned_data = super().clean()
        file_obj = cleaned_data.get("file")
        external_url = cleaned_data.get("external_url")
        has_file = bool(file_obj) or (self._has_existing_file() and not external_url)
        if not has_file and not external_url:
            raise forms.ValidationError("Debes proporcionar un archivo local o una URL externa.")
        if file_obj and external_url:
            raise forms.ValidationError(
                "Debes proporcionar solo un archivo local o solo una URL externa."
            )
        return cleaned_data

    def save(self, commit=True):
        is_existing = bool(self.instance and self.instance.pk)
        family = super().save(commit=False)
        if not commit:
            return family

        if is_existing:
            update_attachment_and_active_version(
                family,
                parent_field_name="datasource",
                parent_instance=family.datasource,
                raw_code=self.cleaned_data.get("attachment_code"),
                version_label=self.cleaned_data.get("version_label", ""),
                status=self.cleaned_data.get("status"),
                file_obj=self.cleaned_data.get("file"),
                external_url=self.cleaned_data.get("external_url"),
                user=family.created_by,
            )
        else:
            create_attachment_with_initial_version(
                family,
                parent_field_name="datasource",
                parent_instance=family.datasource,
                user=family.created_by,
                raw_code=self.cleaned_data.get("attachment_code") or "",
                version_label=self.cleaned_data.get("version_label") or "",
                status=self.cleaned_data.get("status"),
                file_obj=self.cleaned_data.get("file"),
                external_url=self.cleaned_data.get("external_url"),
            )
        return family


class DataSourceAttachmentFilePanelForm(DataSourceAttachmentPanelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["file"].required = not self._has_existing_file()
        self.fields["external_url"].required = False


class DataSourceAttachmentUrlPanelForm(DataSourceAttachmentPanelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["external_url"].required = True
        self.fields["file"].required = False
