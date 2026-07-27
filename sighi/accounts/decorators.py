from functools import wraps

from django.shortcuts import redirect


def superadmin_required(view_func):

    @wraps(view_func)

    def wrapper(request,*args,**kwargs):

        if not request.user.is_authenticated:
            return redirect("login")

        if request.user.perfil.rol != "SUPERADMIN":
            return redirect("dashboard")

        return view_func(request,*args,**kwargs)

    return wrapper


def admin_required(view_func):

    @wraps(view_func)

    def wrapper(request,*args,**kwargs):

        if not request.user.is_authenticated:
            return redirect("login")

        if request.user.perfil.rol not in [

            "SUPERADMIN",

            "ADMIN_CLINICA"

        ]:

            return redirect("dashboard")

        return view_func(request,*args,**kwargs)

    return wrapper


def biomedico_required(view_func):

    @wraps(view_func)

    def wrapper(request,*args,**kwargs):

        if not request.user.is_authenticated:
            return redirect("login")

        if request.user.perfil.rol not in [

            "SUPERADMIN",

            "ADMIN_CLINICA",

            "BIOMEDICO"

        ]:

            return redirect("dashboard")

        return view_func(request,*args,**kwargs)

    return wrapper