from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminRole(BasePermission):
    """Permite acceso solo a usuarios con rol 'admin' o superusuarios."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_superuser or getattr(user, "role", None) == "admin")
        )


class IsAdminOrGestor(BasePermission):
    """Permite acceso a 'admin' y 'gestor'."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_superuser or getattr(user, "role", None) in ("admin", "gestor"))
        )


class RoleReadOnlyOrStaffWrite(BasePermission):
    """
    - 'visitante' y 'usuario': solo lectura (GET, HEAD, OPTIONS) si están autenticados.
    - 'gestor' y 'admin': lectura y escritura (POST, PUT, PATCH, DELETE).
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        role = getattr(user, "role", "visitante")
        if request.method in SAFE_METHODS:
            return role in ("admin", "gestor", "usuario", "visitante") or user.is_superuser

        return user.is_superuser or role in ("admin", "gestor")