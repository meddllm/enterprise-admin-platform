from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate
from django.db.models import Q
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from apps.core.permissions import RbacPermission
from .services import TokenService, SecurityService
from .models import LoginLog, Device, UserProfile
from .serializers import LoginSerializer, UserInfoSerializer
import logging

logger = logging.getLogger('apps')
audit = logging.getLogger('audit')


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # 1. 检查锁定状态
        locked, remaining = SecurityService.check_lockout(data['username'])
        if locked:
            raise BusinessException(ErrorCode.ACCOUNT_LOCKED, f'账户已锁定，请 {remaining} 秒后重试')

        # 2. 条件验证码校验
        if SecurityService.should_show_captcha(data['username']):
            if not data.get('captcha_id') or not data.get('captcha_code'):
                raise BusinessException(ErrorCode.CAPTCHA_REQUIRED, '请输入验证码')
            if not self._verify_captcha(data['captcha_id'], data['captcha_code']):
                raise BusinessException(ErrorCode.CAPTCHA_ERROR, '验证码错误')

        # 3. 身份认证
        user = authenticate(username=data['username'], password=data['password'])
        ip = self._get_ip(request)
        ua = request.META.get('HTTP_USER_AGENT', '')

        if not user:
            SecurityService.record_fail(data['username'])
            self._log(None, data['username'], ip, ua, 'fail', '密码错误')
            raise BusinessException(ErrorCode.UNAUTHENTICATED, '用户名或密码错误')

        if not user.is_active or not user.status:
            raise BusinessException(ErrorCode.UNAUTHENTICATED, '账户已停用')

        # 4. 生成 Token
        SecurityService.clear_fail(data['username'])
        tokens = TokenService.create_tokens(user, data['device_id'], ip, ua)

        # 5. 记录登录日志
        self._log(user, user.username, ip, ua, 'success')
        audit.info(f'用户[{user.username}] 登录成功，IP: {ip}')

        return ApiResponse.success({
            'access': tokens['access'],
            'refresh': tokens['refresh'],
        })

    def _verify_captcha(self, captcha_id, code):
        from django.core.cache import cache
        key = f'captcha:{captcha_id}'
        answer = cache.get(key)
        if answer and answer == str(code):
            cache.delete(key)
            return True
        return False

    def _log(self, user, username, ip, ua, result, reason=''):
        LoginLog.objects.create(
            user=user, username=username, ip=ip,
            user_agent=ua, result=result, fail_reason=reason
        )

    def _get_ip(self, request):
        xff = request.META.get('HTTP_X_FORWARDED_FOR')
        return xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR', '')


class TokenRefreshView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        refresh_str = request.data.get('refresh')
        device_id = request.data.get('device_id')
        if not refresh_str or not device_id:
            raise BusinessException(ErrorCode.PARAM_REQUIRED, '参数缺失')
        try:
            tokens = TokenService.refresh_access(refresh_str, device_id)
            return ApiResponse.success(tokens)
        except Exception:
            raise BusinessException(ErrorCode.TOKEN_EXPIRED, 'RefreshToken 已过期或设备已下线')


class LogoutView(APIView):
    def post(self, request):
        TokenService.revoke_device(request.user, request.device_id)
        return ApiResponse.success(message='已退出登录')


class CaptchaView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        data = SecurityService.generate_captcha()
        return ApiResponse.success(data)


class UserInfoView(APIView):
    def get(self, request):
        serializer = UserInfoSerializer(request.user)
        return ApiResponse.success(serializer.data)


# ── UserViewSet ──────────────────────────────────────────────────────

from rest_framework.decorators import action
from apps.core.viewsets import BaseModelViewSet
from .serializers import (
    UserListSerializer, UserDetailSerializer,
    UserCreateSerializer, UserUpdateSerializer,
)
from apps.rbac.models import Role


class UserViewSet(BaseModelViewSet):
    queryset = UserProfile.objects.prefetch_related('roles').all()
    permission_classes = [RbacPermission]
    permission_resource = 'user'
    permission_map = {'assign_roles': 'sys:user:edit'}

    def get_serializer_class(self):
        if self.action == 'list':
            return UserListSerializer
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ('update', 'partial_update'):
            return UserUpdateSerializer
        return UserDetailSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        # 搜索
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(nickname__icontains=search)
            )

        # 状态筛选
        status = request.query_params.get('status')
        if status == 'true':
            queryset = queryset.filter(is_active=True)
        elif status == 'false':
            queryset = queryset.filter(is_active=False)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        audit.info(f'管理员 [{request.user.username}] 创建了用户 [{user.username}]')
        return ApiResponse.success(UserDetailSerializer(user).data, '用户创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        audit.info(f'管理员 [{request.user.username}] 更新了用户 [{user.username}]')
        return ApiResponse.success(UserDetailSerializer(user).data, '用户更新成功')

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user.id == request.user.id:
            raise BusinessException(ErrorCode.PARAM_INVALID, '不能删除自己')
        username = user.username
        user.delete()
        audit.info(f'管理员 [{request.user.username}] 删除了用户 [{username}]')
        return ApiResponse.success(message='用户已删除')

    @action(detail=True, methods=['post'], url_path='assign-roles')
    def assign_roles(self, request, pk=None):
        user = self.get_object()
        role_ids = request.data.get('role_ids', [])
        roles = Role.objects.filter(id__in=role_ids, status=True)
        user.roles.set(roles)
        audit.info(f'管理员 [{request.user.username}] 为用户 [{user.username}] 分配了角色')
        return ApiResponse.success(message='角色分配成功')
