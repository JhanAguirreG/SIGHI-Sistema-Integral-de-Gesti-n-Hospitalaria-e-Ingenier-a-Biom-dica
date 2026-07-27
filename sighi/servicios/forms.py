from django import forms

from inspecciones.models import Servicio


class ServicioForm(forms.ModelForm):

    class Meta:

        model = Servicio

        fields = [
            "institucion",
            "nombre",
        ]

        widgets = {

            "institucion": forms.Select(
                attrs={
                    "class":"form-select"
                }
            ),

            "nombre": forms.TextInput(
                attrs={
                    "class":"form-control"
                }
            )

        }