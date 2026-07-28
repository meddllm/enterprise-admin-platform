from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate
from apps.core.response import ApiResponse
from apps.core.error_codes import ErrorCode
from apps.core.exceptions import BusinessException
from .services import TokenService, SecurityService
from .models import LoginLog, Device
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

        if not user.is_active:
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
