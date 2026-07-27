from django.urls import path

from . import views

urlpatterns=[

    path(
        "",
        views.lista_instituciones,
        name="lista_instituciones"
    ),

    path(
        "nuevo/",
        views.crear_institucion,
        name="crear_institucion"
    ),

    path(
        "editar/<int:id>/",
        views.editar_institucion,
        name="editar_institucion"
    ),

    path(
        "eliminar/<int:id>/",
        views.eliminar_institucion,
        name="eliminar_institucion"
    ),

]