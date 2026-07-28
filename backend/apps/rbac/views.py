from rest_framework import viewsets
from rest_framework.decorators import action
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from .models import Role, Permission
from .serializers import RoleListSerializer, RoleDetailSerializer, RoleCreateSerializer, PermissionSerializer


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()

    def get_serializer_class(self):
        if self.action == 'list':
            return RoleListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return RoleCreateSerializer
        return RoleDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = serializer.save()
        return ApiResponse.success(RoleDetailSerializer(role).data, '角色创建成功')

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        role.delete()
        return ApiResponse.success(message='角色已删除')

    @action(detail=True, methods=['post'], url_path='assign-permissions')
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        permission_ids = request.data.get('permission_ids', [])
        permissions = Permission.objects.filter(id__in=permission_ids, status=True)
        role.permissions.set(permissions)
        return ApiResponse.success(message='权限分配成功')


class PermissionListViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.filter(status=True)
    serializer_class = PermissionSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)
