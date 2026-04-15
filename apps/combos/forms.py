"""
Forms for combos app.
"""
from django import forms
from .models import Combo, RegistroRetiro


class BusquedaForm(forms.Form):
    """Form for searching by cedula."""

    cedula = forms.CharField(
        max_length=20,
        label='Cédula',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese la cédula a buscar...',
            'autocomplete': 'off',
        })
    )


class RegistroForm(forms.ModelForm):
    """Form for creating a new combo pickup registration."""

    class Meta:
        model = RegistroRetiro
        fields = ['cedula', 'nombre_completo', 'telefono', 'unidad_adscripcion', 'combo', 'observaciones']
        widgets = {
            'cedula': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de cédula',
            }),
            'nombre_completo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre completo de la persona',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono de contacto (opcional)',
            }),
            'unidad_adscripcion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Unidad de adscripción',
            }),
            'combo': forms.Select(attrs={
                'class': 'form-control',
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones adicionales (opcional)',
            }),
        }
