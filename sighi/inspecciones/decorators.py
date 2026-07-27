from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def rol_requerido(*roles_permitidos):
    """
    Decorador para restringir vistas por rol.
    Uso:
        @login_required
        @rol_requerido("SUPERADMIN", "ADMIN_CLINICA")
        def mi_vista(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            perfil = getattr(request.user, 'perfilusuario', None)
            if perfil is None:
                messages.error(request, "Tu usuario no tiene perfil asignado.")
                return redirect('login')

            if perfil.rol not in roles_permitidos:
                messages.error(request, "No tienes permisos para acceder a esta sección.")
                return redirect('dashboard')

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator