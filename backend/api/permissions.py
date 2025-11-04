from rest_framework import permissions

class IsAdminUser(permissions.BasePermission):
    """
    Permite acesso apenas para usuários admin
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permite acesso ao dono do objeto ou admin
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj.user == request.user