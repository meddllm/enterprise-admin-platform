import logging
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.core.cache import cache
from apps.core.viewsets import BaseModelViewSet
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from apps.core.permissions import RbacPermission
from .models import SysConfig
from .serializers import SysConfigListSerializer, SysConfigDetailSerializer, SysConfigUpdateSerializer

audit_logger = logging.getLogger('audit')

# 安全类配置编码（修改时需记录审计日志）
SECURITY_CONFIG_CODES = {
    'sys.pwd_level', 'sys.login_retry', 'sys.lock_minutes',
    'sys.session_max', 'sys.captcha_after', 'sys.data_scope',
}


class SysConfigViewSet(BaseModelViewSet):
    queryset = SysConfig.objects.all()
    permission_classes = [RbacPermission]
    permission_resource = 'config'

    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return SysConfigUpdateSerializer
        return SysConfigListSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return ApiResponse.success(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = SysConfigDetailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        config = serializer.save()
        audit_logger.info(f'Config created: {config.code} by user {request.user.username}')
        self._sync_cache(config)
        return ApiResponse.success(SysConfigDetailSerializer(config).data, '配置创建成功')

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        old_value = instance.value
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        config = serializer.save()

        # 安全类配置记录审计日志
        if config.code in SECURITY_CONFIG_CODES:
            audit_logger.info(
                f'Security config changed: {config.code} '
                f'from "{old_value}" to "{config.value}" by user {request.user.username}'
            )

        self._sync_cache(config)
        return ApiResponse.success(SysConfigDetailSerializer(config).data, '配置更新成功')

    def destroy(self, request, *args, **kwargs):
        config = self.get_object()
        code = config.code
        config.delete()
        cache.delete(code)
        cache.delete(f'sysconfig:{code}')
        audit_logger.info(f'Config deleted: {code} by user {request.user.username}')
        return ApiResponse.success(message='配置已删除')

    def _sync_cache(self, config):
        """同步配置到 Redis 缓存"""
        cache.set(config.code, config.value, timeout=None)
        cache.set(f'sysconfig:{config.code}', config.value, timeout=None)


class PublicConfigView(APIView):
    """公开配置接口（系统名称、Logo等前端登录页使用）"""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        configs = SysConfig.objects.filter(status=True)
        data = {}
        for c in configs:
            data[c.code] = c.value
        return ApiResponse.success(data)
