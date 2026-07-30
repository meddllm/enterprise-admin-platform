from rest_framework.views import APIView
from rest_framework.decorators import action
from apps.core.viewsets import BaseModelViewSet, BaseReadOnlyModelViewSet
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from apps.core.permissions import RbacPermission
from .models import Role, Permission, Menu
from .serializers import RoleListSerializer, RoleDetailSerializer, RoleCreateSerializer, PermissionSerializer, MenuSerializer
from .services import PermissionService


class RoleViewSet(BaseModelViewSet):
    queryset = Role.objects.all()
    permission_classes = [RbacPermission]
    permission_resource = 'role'
    permission_map = {'assign_permissions': 'sys:role:edit'}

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


class PermissionListViewSet(BaseReadOnlyModelViewSet):
    queryset = Permission.objects.filter(status=True)
    serializer_class = PermissionSerializer
    permission_classes = [RbacPermission]
    permission_map = {'list': 'sys:role:list', 'retrieve': 'sys:role:list'}

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)


class MenuViewSet(BaseModelViewSet):
    queryset = Menu.objects.all()
    serializer_class = MenuSerializer
    permission_classes = [RbacPermission]
    permission_resource = 'menu'
    permission_map = {'full_tree': 'sys:role:list'}

    def list(self, request, *args, **kwargs):
        """返回完整菜单树（不分页）"""
        menus = Menu.objects.filter(status=True).order_by('sort')
        tree = self._build_tree(menus)
        return ApiResponse.success(tree)

    def _build_tree(self, menus, parent=None):
        tree = []
        for menu in menus:
            if menu.parent_id != (parent.id if parent else None):
                continue
            item = MenuSerializer(menu).data
            children = self._build_tree(menus, menu)
            if children:
                item['children'] = children
            tree.append(item)
        return tree

    def destroy(self, request, *args, **kwargs):
        menu = self.get_object()
        if menu.children.exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '请先删除子菜单')
        menu.delete()
        return ApiResponse.success(message='菜单已删除')

    @action(detail=False, methods=['get'], url_path='tree')
    def full_tree(self, request):
        """返回带权限编码的完整菜单树（供角色分配）"""
        menus = Menu.objects.filter(status=True).order_by('sort')
        tree = self._build_full_tree(menus)
        return ApiResponse.success(tree)

    def _build_full_tree(self, menus, parent=None):
        tree = []
        for menu in menus:
            if menu.parent_id != (parent.id if parent else None):
                continue
            item = {'id': menu.id, 'name': menu.name, 'type': menu.type,
                    'permission_code': menu.permission_code, 'path': menu.path}
            children = self._build_full_tree(menus, menu)
            if children:
                item['children'] = children
            tree.append(item)
        return tree


class MyPermissionsView(APIView):
    def get(self, request):
        permissions = PermissionService.get_user_permissions(request.user)
        menus = PermissionService.get_user_menus(request.user)
        return ApiResponse.success({
            'permissions': list(permissions),
            'menus': menus,
        })
