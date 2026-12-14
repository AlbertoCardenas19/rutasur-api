from rest_framework.permissions import BasePermission, SAFE_METHODS


class PermisosPorRol(BasePermission):
    message = 'No tienes permisos para realizar esta operación.'

    def has_permission(self, request, view):
        usuario = request.user

        if not usuario or not usuario.is_authenticated:
            return False

        if usuario.is_superuser:
            return True

        if usuario.groups.filter(name='Administrador').exists():
            return True

        if usuario.groups.filter(name='Tecnico').exists():
            if request.method in SAFE_METHODS:
                return True

            ruta = request.resolver_match.url_name

            return (
                ruta in ('ordenes_list', 'orden_detalle')
                and request.method in ('POST', 'PUT', 'PATCH')
            )

        return False
