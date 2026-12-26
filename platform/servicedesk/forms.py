from django import forms
from .models import AccessRequest
from core.models import DataSource
from .models import AccessRequest

class AccessRequestForm(forms.ModelForm):
    datasource = forms.ModelChoiceField(
        queryset=DataSource.objects.filter(status=DataSource.Status.PUBLISHED),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Fuente de Datos"
    )

    class Meta:
        model = AccessRequest
        fields = ['datasource', 'requested_level', 'justification']
        widgets = {
            'justification': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'requested_level': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        datasource_initial = kwargs.pop('datasource', None)
        super().__init__(*args, **kwargs)
        if datasource_initial:
            self.fields['datasource'].initial = datasource_initial
            self.fields['datasource'].widget = forms.HiddenInput()

class AccessRequestReviewForm(forms.ModelForm):
    action = forms.ChoiceField(
        choices=[('approve', 'Aprobar'), ('reject', 'Rechazar')],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    provisioned_account = forms.CharField(
        max_length=255, 
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Ej. juan.perez@empresa.com o DBUserX (Opcional)'
        }),
        label="Cuenta Externa Habilitada"
    )

    class Meta:
        model = AccessRequest
        fields = ['review_comment', 'provisioned_account']
        widgets = {
            'review_comment': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Opcional'}),
        }
