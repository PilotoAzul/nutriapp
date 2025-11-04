from django import forms
from .models import Usuario, Comida
from django.db.models.signals import post_save
from django.dispatch import receiver


class UsuarioForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = [
            'nombre',
            'edad',
            'peso',
            'altura',
            'genero',
            'nivel_actividad',
            'horario_alimentacion',
            'preferencias'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'edad': forms.NumberInput(attrs={'class': 'form-control'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control'}),
            'altura': forms.NumberInput(attrs={'class': 'form-control'}),
            'genero': forms.TextInput(attrs={'class': 'form-control'}),
            'nivel_actividad': forms.TextInput(attrs={'class': 'form-control'}),
            'horario_alimentacion': forms.TextInput(attrs={'class': 'form-control'}),
            'preferencias': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ComidaForm(forms.ModelForm):
    class Meta:
        model = Comida
        fields = ['nombre', 'calorias', 'proteinas', 'carbohidratos', 'grasas', 'tiempo_preparacion', 'categoria']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'calorias': forms.NumberInput(attrs={'class': 'form-control'}),
            'proteinas': forms.NumberInput(attrs={'class': 'form-control'}),
            'carbohidratos': forms.NumberInput(attrs={'class': 'form-control'}),
            'grasas': forms.NumberInput(attrs={'class': 'form-control'}),
            'tiempo_preparacion': forms.NumberInput(attrs={'class': 'form-control'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control'}),
        }

from django import forms

class LoginForm(forms.Form):
    username = forms.CharField(label='Usuario', max_length=100)
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)
