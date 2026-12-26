from django import forms
from core.models import User

class ProfileUpdateForm(forms.ModelForm):
    """
    Formulario para la edición controlada del perfil de usuario desde el Site.
    Solo permite editar campos personales.
    Los campos administrativos (organization, is_staff, etc) deben gestionarse desde el Panel.
    """
    class Meta:
        model = User
        fields = [
            "first_name",
            "second_name",
            "father_lastname",
            "mother_lastname",
            "email",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "second_name": forms.TextInput(attrs={"class": "form-control"}),
            "father_lastname": forms.TextInput(attrs={"class": "form-control"}),
            "mother_lastname": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }
