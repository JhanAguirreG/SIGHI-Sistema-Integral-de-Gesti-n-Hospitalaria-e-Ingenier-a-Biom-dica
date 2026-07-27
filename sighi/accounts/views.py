from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import LoginForm


def login_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request, data=request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            usuario = form.cleaned_data["username"]
            password = form.cleaned_data["password"]

            user = authenticate(
                username=usuario,
                password=password
            )

            if user is not None:

                login(request, user)

                return redirect("dashboard")

        messages.error(
            request,
            "Usuario o contraseña incorrectos."
        )

    return render(
        request,
        "accounts/login.html",
        {
            "form": form
        }
    )


@login_required
def dashboard(request):

    perfil = request.user.perfilusuario

    if perfil.rol == "SUPERADMIN":

        return render(
            request,
            "accounts/dashboard_superadmin.html"
        )

    elif perfil.rol == "ADMIN_CLINICA":

        return render(
            request,
            "accounts/dashboard_admin.html"
        )

    else:

        return render(
            request,
            "accounts/dashboard_biomedico.html"
        )


@login_required
def logout_view(request):

    logout(request)

    return redirect("login")