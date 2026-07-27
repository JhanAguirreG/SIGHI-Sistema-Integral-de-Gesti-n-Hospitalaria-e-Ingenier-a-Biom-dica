from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import PerfilUsuario

from inspecciones.models import Institucion
from .forms import InstitucionForm


# ==========================================
# LISTADO
# ==========================================

@login_required
def lista_instituciones(request):

    perfil = request.user.perfilusuario

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    instituciones = Institucion.objects.all().order_by("nombre")

    return render(
        request,
        "instituciones/lista.html",
        {
            "instituciones": instituciones
        }
    )


# ==========================================
# NUEVA
# ==========================================

@login_required
def crear_institucion(request):

    perfil = request.user.perfilusuario

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    form = InstitucionForm(request.POST or None)

    if form.is_valid():

        form.save()

        return redirect("lista_instituciones")

    return render(
        request,
        "instituciones/formulario.html",
        {
            "form": form,
            "titulo": "Nueva Institución"
        }
    )


# ==========================================
# EDITAR
# ==========================================

@login_required
def editar_institucion(request,id):

    perfil = request.user.perfilusuario

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    institucion = get_object_or_404(
        Institucion,
        id=id
    )

    form = InstitucionForm(
        request.POST or None,
        instance=institucion
    )

    if form.is_valid():

        form.save()

        return redirect("lista_instituciones")

    return render(
        request,
        "instituciones/formulario.html",
        {
            "form": form,
            "titulo":"Editar Institución"
        }
    )


# ==========================================
# ELIMINAR
# ==========================================

@login_required
def eliminar_institucion(request,id):

    perfil = request.user.perfilusuario

    if perfil.rol != "SUPERADMIN":
        return redirect("dashboard")

    institucion = get_object_or_404(
        Institucion,
        id=id
    )

    if request.method=="POST":

        institucion.delete()

        return redirect("lista_instituciones")

    return render(
        request,
        "instituciones/eliminar.html",
        {
            "institucion":institucion
        }
    )
