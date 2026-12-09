from rest_framework import permissions

class EsOrganizadorOSoloLectura(permissions.BasePermission):
    message = 'Solo el organizador puede modificarlo.'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.organizador == request.user