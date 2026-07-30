from rest_framework.decorators import action
from apps.core.viewsets import BaseModelViewSet
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from apps.core.permissions import RbacPermission
from apps.rbac.services import PermissionService
from .models import Group, Company, Department, UserDepartment, DepartmentAdmin
from .serializers import (
    GroupListSerializer, GroupDetailSerializer, GroupCreateSerializer,
    CompanyListSerializer, CompanyDetailSerializer, CompanyCreateSerializer,
    DepartmentListSerializer, DepartmentDetailSerializer, DepartmentCreateSerializer,
    DepartmentTreeSerializer,
    UserDepartmentSerializer, UserDepartmentCreateSerializer,
    DepartmentAdminSerializer,
)


# ── GroupViewSet ────────────────────────────────────────────────────

class GroupViewSet(BaseModelViewSet):
    queryset = Group.objects.all()
    permission_classes = [RbacPermission]
    permission_resource = 'group'

    def get_serializer_class(self):
        if self.action == 'list':
            return GroupListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return GroupCreateSerializer
        return GroupDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group = serializer.save()
        return ApiResponse.success(GroupDetailSerializer(group).data, '集团创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        group = serializer.save()
        return ApiResponse.success(GroupDetailSerializer(group).data, '集团更新成功')

    def destroy(self, request, *args, **kwargs):
        group = self.get_object()
        if group.companies.exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该集团下存在关联公司，请先删除所有公司')
        group.delete()
        return ApiResponse.success(message='集团已删除')


# ── CompanyViewSet ──────────────────────────────────────────────────

class CompanyViewSet(BaseModelViewSet):
    queryset = Company.objects.select_related('group').all()
    permission_classes = [RbacPermission]
    permission_resource = 'company'

    def get_serializer_class(self):
        if self.action == 'list':
            return CompanyListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return CompanyCreateSerializer
        return CompanyDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        company = serializer.save()
        return ApiResponse.success(CompanyDetailSerializer(company).data, '公司创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        company = serializer.save()
        return ApiResponse.success(CompanyDetailSerializer(company).data, '公司更新成功')

    def destroy(self, request, *args, **kwargs):
        company = self.get_object()
        if company.departments.exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该公司下存在关联部门，请先删除所有部门')
        company.delete()
        return ApiResponse.success(message='公司已删除')


# ── DepartmentViewSet ──────────────────────────────────────────────

class DepartmentViewSet(BaseModelViewSet):
    queryset = Department.objects.select_related('company', 'parent').all()
    permission_classes = [RbacPermission]
    permission_resource = 'dept'
    permission_map = {'full_tree': 'sys:dept:list'}

    def get_serializer_class(self):
        if self.action == 'list':
            return DepartmentListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return DepartmentCreateSerializer
        return DepartmentDetailSerializer

    def list(self, request, *args, **kwargs):
        """返回部门树（支持详情维度筛选）"""
        company_id = request.query_params.get('company_id')
        if company_id:
            departments = Department.objects.filter(
                company_id=company_id, status=True
            ).order_by('sort')
        else:
            departments = Department.objects.filter(status=True).order_by('sort')
        tree = self._build_tree(departments)
        return ApiResponse.success(tree)

    def _build_tree(self, departments, parent=None):
        tree = []
        for dept in departments:
            if dept.parent_id != (parent.id if parent else None):
                continue
            item = DepartmentDetailSerializer(dept).data
            children = self._build_tree(departments, dept)
            if children:
                item['children'] = children
            tree.append(item)
        return tree

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dept = serializer.save()
        return ApiResponse.success(DepartmentDetailSerializer(dept).data, '部门创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        dept = serializer.save()
        return ApiResponse.success(DepartmentDetailSerializer(dept).data, '部门更新成功')

    def destroy(self, request, *args, **kwargs):
        dept = self.get_object()
        if dept.children.exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该部门下存在子部门，请先删除所有子部门')
        if dept.user_departments.exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该部门下存在关联用户，请先移除所有用户')
        dept.delete()
        return ApiResponse.success(message='部门已删除')

    @action(detail=False, methods=['get'], url_path='tree', url_name='tree')
    def full_tree(self, request):
        """返回完整部门树（含全部字段，供选择器使用）"""
        company_id = request.query_params.get('company_id')
        if company_id:
            departments = Department.objects.filter(
                company_id=company_id, status=True
            ).order_by('sort')
        else:
            departments = Department.objects.filter(status=True).order_by('sort')
        tree = self._build_full_tree(departments)
        return ApiResponse.success(tree)

    def _build_full_tree(self, departments, parent=None):
        tree = []
        for dept in departments:
            if dept.parent_id != (parent.id if parent else None):
                continue
            item = DepartmentTreeSerializer(dept).data
            children = self._build_full_tree(departments, dept)
            if children:
                item['children'] = children
            tree.append(item)
        return tree


# ── UserDepartmentViewSet ─────────────────────────────────────────

class UserDepartmentViewSet(BaseModelViewSet):
    """用户-部门关联管理"""
    queryset = UserDepartment.objects.select_related('user', 'department').all()
    serializer_class = UserDepartmentSerializer
    permission_classes = [RbacPermission]
    permission_map = {
        'list': 'sys:dept:list',
        'retrieve': 'sys:dept:list',
        'create': 'sys:user:edit',
        'update': 'sys:user:edit',
        'partial_update': 'sys:user:edit',
        'destroy': 'sys:user:edit',
    }

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return UserDepartmentCreateSerializer
        return UserDepartmentSerializer

    def list(self, request, *args, **kwargs):
        user_id = request.query_params.get('user_id')
        department_id = request.query_params.get('department_id')
        queryset = self.get_queryset()
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ud = serializer.save()
        return ApiResponse.success(UserDepartmentSerializer(ud).data, '用户部门关联成功')

    def destroy(self, request, *args, **kwargs):
        ud = self.get_object()
        ud.delete()
        return ApiResponse.success(message='已移除用户部门关联')

    @action(detail=False, methods=['get'], url_path='my-departments', url_name='my-departments')
    def my_departments(self, request):
        """当前用户所属部门列表"""
        uds = UserDepartment.objects.filter(
            user=request.user, status='active'
        ).select_related('department', 'department__company')
        result = []
        for ud in uds:
            result.append({
                'id': ud.id,
                'department_id': ud.department_id,
                'department_name': ud.department.name,
                'department_code': ud.department.code,
                'company_id': ud.department.company_id,
                'company_name': ud.department.company.name,
                'is_primary': ud.is_primary,
                'status': ud.status,
            })
        return ApiResponse.success(result)

    @action(detail=False, methods=['post'], url_path='set-primary', url_name='set-primary')
    def set_primary(self, request):
        """设置用户主部门"""
        user_id = int(request.data.get('user_id', request.user.id))
        can_manage_users = (
            getattr(request.user, 'is_superuser', False) or
            PermissionService.has_permission(request.user, 'sys:user:edit')
        )
        if user_id != request.user.id and not can_manage_users:
            raise BusinessException(ErrorCode.PERMISSION_DENIED, 'No permission to change another user department')
        department_id = request.data.get('department_id')
        if not department_id:
            raise BusinessException(ErrorCode.PARAM_REQUIRED, '请提供部门ID')
        # 取消当前主部门
        UserDepartment.objects.filter(user_id=user_id, is_primary=True).update(is_primary=False)
        # 设置新主部门
        updated = UserDepartment.objects.filter(user_id=user_id, department_id=department_id).update(is_primary=True)
        if not updated:
            raise BusinessException(ErrorCode.NOT_FOUND, '用户部门关联不存在')
        return ApiResponse.success(message='主部门设置成功')


# ── DepartmentAdminViewSet ────────────────────────────────────────

class DepartmentAdminViewSet(BaseModelViewSet):
    """部门管理员管理"""
    queryset = DepartmentAdmin.objects.select_related('user', 'department').all()
    serializer_class = DepartmentAdminSerializer
    permission_classes = [RbacPermission]
    permission_map = {
        'list': 'sys:dept:list',
        'retrieve': 'sys:dept:list',
        'create': 'sys:dept:edit',
        'destroy': 'sys:dept:edit',
        'managed_users': 'sys:dept:list',
    }

    def list(self, request, *args, **kwargs):
        department_id = request.query_params.get('department_id')
        queryset = self.get_queryset()
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)

    def create(self, request, *args, **kwargs):
        user_id = request.data.get('user')
        department_id = request.data.get('department')
        if DepartmentAdmin.objects.filter(user_id=user_id, department_id=department_id).exists():
            raise BusinessException(ErrorCode.PARAM_INVALID, '该用户已是此部门的管理员')
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        da = serializer.save()
        return ApiResponse.success(DepartmentAdminSerializer(da).data, '部门管理员设置成功')

    def destroy(self, request, *args, **kwargs):
        da = self.get_object()
        da.delete()
        return ApiResponse.success(message='已移除部门管理员')

    @action(detail=False, methods=['get'], url_path='my-managed', url_name='my-managed')
    def my_managed(self, request):
        """当前用户管理的部门列表"""
        das = DepartmentAdmin.objects.filter(
            user=request.user
        ).select_related('department', 'department__company')
        result = []
        for da in das:
            dept = da.department
            # 收集本级及所有下级部门ID
            child_ids = self._get_descendant_ids(dept)
            result.append({
                'department_id': dept.id,
                'department_name': dept.name,
                'department_code': dept.code,
                'company_id': dept.company_id,
                'company_name': dept.company.name,
                'managed_department_ids': [dept.id] + child_ids,
            })
        return ApiResponse.success(result)

    def _get_descendant_ids(self, department):
        """递归获取所有下级部门ID"""
        ids = []
        for child in department.children.filter(status=True):
            ids.append(child.id)
            ids.extend(self._get_descendant_ids(child))
        return ids

    @action(detail=False, methods=['get'], url_path='managed-users', url_name='managed-users')
    def managed_users(self, request):
        """部门管理员查看管辖范围内用户"""
        department_id = request.query_params.get('department_id')
        if not department_id:
            raise BusinessException(ErrorCode.PARAM_REQUIRED, '请提供部门ID')

        # 验证当前用户是否是该部门的管理员
        if not DepartmentAdmin.objects.filter(user=request.user, department_id=department_id).exists():
            raise BusinessException(ErrorCode.DATA_SCOPE_DENIED, '您不是该部门的管理员')

        dept = Department.objects.get(id=department_id)
        managed_dept_ids = [dept.id] + self._get_descendant_ids(dept)
        uds = UserDepartment.objects.filter(
            department_id__in=managed_dept_ids
        ).select_related('user', 'department').order_by('department__sort', 'user__username')

        from apps.account.serializers import UserInfoSerializer
        result = []
        for ud in uds:
            user_data = UserInfoSerializer(ud.user).data
            user_data['department_name'] = ud.department.name
            user_data['is_primary'] = ud.is_primary
            user_data['join_status'] = ud.status
            result.append(user_data)
        return ApiResponse.success(result)
