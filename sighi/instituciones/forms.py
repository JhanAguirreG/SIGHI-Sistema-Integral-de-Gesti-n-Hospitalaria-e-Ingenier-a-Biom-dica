from django import forms
from inspecciones.models import Institucion


class InstitucionForm(forms.ModelForm):

    class Meta:

        model = Institucion

        fields = [
            "nombre",
            "nit",
            "direccion",
            "telefono",
            "email",
            "activa",
        ]

        widgets = {

            "nombre": forms.TextInput(
                attrs={"class": "form-control"}
            ),

            "nit": forms.TextInput(
                attrs={"class": "form-control"}
            ),

            "direccion": forms.TextInput(
                attrs={"class": "form-control"}
            ),

            "telefono": forms.TextInput(
                attrs={"class": "form-control"}
            ),

            "email": forms.EmailInput(
                attrs={"class": "form-control"}
            ),

            "activa": forms.CheckboxInput(
                attrs={"class": "form-check-input"}
            ),
        }