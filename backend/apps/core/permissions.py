from rest_framework.permissions import BasePermission

from apps.rbac.services import PermissionService


class RbacPermission(BasePermission):
    message = '无此操作权限'

    action_map = {
        'list': 'list',
        'retrieve': 'list',
        'create': 'create',
        'update': 'edit',
        'partial_update': 'edit',
        'destroy': 'delete',
    }

    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        if not user or not getattr(user, 'is_authenticated', False):
            return False
        if getattr(user, 'is_superuser', False):
            return True

        permission_map = getattr(view, 'permission_map', {})
        action = getattr(view, 'action', None)
        required = permission_map.get(action)

        if required is None:
            resource = getattr(view, 'permission_resource', None)
            operation = self.action_map.get(action)
            required = f'sys:{resource}:{operation}' if resource and operation else None

        return True if not required else PermissionService.has_permission(user, required)
