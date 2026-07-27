from django import forms

from .models import (
    Institucion,
    Servicio,
    Equipo,
)
from accounts.models import PerfilUsuario


class InstitucionForm(forms.ModelForm):

    class Meta:

        model = Institucion

        fields = "__all__"

        widgets = {

            "nombre": forms.TextInput(
                attrs={
                    "class":"form-control"
                }
            )

        }


class ServicioForm(forms.ModelForm):

    class Meta:

        model = Servicio

        fields="__all__"

        widgets={

            "nombre":forms.TextInput(
                attrs={
                    "class":"form-control"
                }
            ),

            "institucion":forms.Select(
                attrs={
                    "class":"form-select"
                }
            )

        }


class EquipoForm(forms.ModelForm):

    class Meta:

        model=Equipo

        fields="__all__"

        widgets={

            "nombre":forms.TextInput(attrs={"class":"form-control"}),

            "marca":forms.TextInput(attrs={"class":"form-control"}),

            "modelo":forms.TextInput(attrs={"class":"form-control"}),

            "serie":forms.TextInput(attrs={"class":"form-control"}),

            "activo_fijo":forms.TextInput(attrs={"class":"form-control"}),

            "invima":forms.TextInput(attrs={"class":"form-control"}),

            "fabricante":forms.TextInput(attrs={"class":"form-control"}),

            "riesgo":forms.TextInput(attrs={"class":"form-control"}),

            "ubicacion":forms.TextInput(attrs={"class":"form-control"}),

            "estado":forms.Select(
                choices=[
                    ("ACTIVO","ACTIVO"),
                    ("FUERA DE SERVICIO","FUERA DE SERVICIO")
                ],
                attrs={"class":"form-select"}
            ),

            "servicio":forms.Select(attrs={"class":"form-select"}),

            "periodicidad":forms.NumberInput(attrs={"class":"form-control"}),

            "observaciones":forms.Textarea(
                attrs={
                    "class":"form-control",
                    "rows":3
                }
            ),

        }