"""
Forms for combos app.
"""
from django import forms
from .models import Combo, Trabajador, RegistroRetiro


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


class RegistroTrabajadorForm(forms.ModelForm):
    """Form for creating a new worker manually."""

    class Meta:
        model = Trabajador
        fields = ['cedula', 'nombre', 'apellido', 'telefono', 'email', 'unidad_adscripcion', 'cargo']
        widgets = {
            'cedula': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de cédula',
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre',
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellido',
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono de contacto (opcional)',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Correo electrónico (opcional)',
            }),
            'unidad_adscripcion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Unidad de adscripción',
            }),
            'cargo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cargo',
            }),
        }
