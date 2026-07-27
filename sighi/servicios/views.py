from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from inspecciones.models import Servicio

from .forms import ServicioForm


@login_required
def lista_servicios(request):

    perfil = request.user.perfil

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    servicios = Servicio.objects.select_related(
        "institucion"
    ).order_by(
        "institucion__nombre",
        "nombre"
    )

    return render(
        request,
        "servicios/lista.html",
        {
            "servicios": servicios
        }
    )


@login_required
def crear_servicio(request):

    perfil = request.user.perfil

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    form = ServicioForm(
        request.POST or None
    )

    if form.is_valid():

        form.save()

        return redirect("lista_servicios")

    return render(
        request,
        "servicios/formulario.html",
        {
            "form": form,
            "titulo": "Nuevo Servicio"
        }
    )


@login_required
def editar_servicio(request,id):

    perfil = request.user.perfil

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    servicio = get_object_or_404(
        Servicio,
        id=id
    )

    form = ServicioForm(
        request.POST or None,
        instance=servicio
    )

    if form.is_valid():

        form.save()

        return redirect("lista_servicios")

    return render(
        request,
        "servicios/formulario.html",
        {
            "form": form,
            "titulo":"Editar Servicio"
        }
    )


@login_required
def eliminar_servicio(request,id):

    perfil = request.user.perfil

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    servicio = get_object_or_404(
        Servicio,
        id=id
    )

    if request.method=="POST":

        servicio.delete()

        return redirect("lista_servicios")

    return render(
        request,
        "servicios/eliminar.html",
        {
            "servicio": servicio
        }
    )