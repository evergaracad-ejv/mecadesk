from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse


def role_required(allowed_roles=[]):
    """
    Decorador de control de acceso basado en roles (RBAC).
    Verifica que el usuario esté autenticado y posea un rol permitido
    (o sea superusuario); de lo contrario, lanza PermissionDenied (HTTP 403).
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and (
                request.user.role in allowed_roles or request.user.is_superuser
            ):
                return view_func(request, *args, **kwargs)
            raise PermissionDenied

        return _wrapped_view

    return decorator


@login_required
@role_required(allowed_roles=["admin"])
def dashboard_admin_view(request):
    """Endpoint restringido exclusivamente al rol de Administrador."""
    return JsonResponse(
        {
            "message": "Acceso autorizado para Administrador",
            "user": request.user.username,
        }
    )


@login_required
@role_required(allowed_roles=["admin", "gestor"])
def dashboard_gestor_view(request):
    """Endpoint accesible para usuarios con rol Gestor o Administrador."""
    return JsonResponse(
        {
            "message": "Acceso autorizado para Gestor o Admin",
            "user": request.user.username,
        }
    )


@login_required
@role_required(allowed_roles=["admin", "gestor", "usuario", "mecanico"])
def dashboard_mecanico_view(request):
    """Endpoint operativo para Mecánico / Usuario, Gestor o Administrador."""
    return JsonResponse(
        {
            "message": "Acceso autorizado para Mecánico / Usuario",
            "user": request.user.username,
        }
    )