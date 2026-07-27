
from django.urls import path
from . import views

urlpatterns = [
    path('', views.seleccionar_servicio, name='seleccionar'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('cargar-servicios/', views.cargar_servicios, name='cargar_servicios'),
    path('nueva/', views.nueva_inspeccion, name='nueva_inspeccion'),
    path('historial/', views.lista_inspecciones, name='lista_inspecciones'),
# CRUD Instituciones

path(
    "instituciones/",
    views.lista_instituciones,
    name="lista_instituciones"
),

path(
    "instituciones/nueva/",
    views.crear_institucion,
    name="crear_institucion"
),

path(
    "instituciones/<int:id>/editar/",
    views.editar_institucion,
    name="editar_institucion"
),

path(
    "instituciones/<int:id>/eliminar/",
    views.eliminar_institucion,
    name="eliminar_institucion"
),
]