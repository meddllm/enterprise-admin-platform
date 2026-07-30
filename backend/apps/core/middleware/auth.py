from django.http import JsonResponse
from apps.core.error_codes import ErrorCode

# 白名单路径 — 无需鉴权
WHITELIST = [
    '/api/auth/login/',
    '/api/auth/captcha/',
    '/api/auth/refresh/',
    '/api/public/config/',
    '/api/dict/entries-by-type/',
]


class AuthMiddleware:
    """JWT 鉴权中间件：从 Authorization header 提取并验证 Bearer token"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path.rstrip('/') + '/'

        # 白名单路径跳过鉴权
        for whitelist in WHITELIST:
            if path.startswith(whitelist):
                return self.get_response(request)

        # 非 API 路径跳过（如 admin, static 等）
        if not path.startswith('/api/'):
            return self.get_response(request)

        # 提取 Bearer token
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        token = None
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]

        if not token:
            return JsonResponse({
                'code': ErrorCode.UNAUTHENTICATED,
                'data': None,
                'message': '请先登录',
            }, status=401)

        # 验证 JWT Access Token
        try:
            from rest_framework_simplejwt.tokens import AccessToken
            validated = AccessToken(token)
            request.user_id = validated.get('user_id')
            request.device_id = validated.get('device_id')

            try:
                from apps.account.models import UserProfile
                request.user = UserProfile.objects.get(id=request.user_id)
            except Exception:
                return JsonResponse({
                    'code': ErrorCode.UNAUTHENTICATED,
                    'data': None,
                    'message': '用户不存在',
                }, status=401)

            if not request.user.is_active or not request.user.status:
                return JsonResponse({
                    'code': ErrorCode.UNAUTHENTICATED,
                    'data': None,
                    'message': '账号已停用',
                }, status=401)

            if not request.device_id:
                return JsonResponse({
                    'code': ErrorCode.TOKEN_INVALID,
                    'data': None,
                    'message': 'Token无效',
                }, status=401)

            from apps.account.models import Device
            if not Device.objects.filter(
                user=request.user,
                device_id=request.device_id,
                is_active=True,
            ).exists():
                return JsonResponse({
                    'code': ErrorCode.TOKEN_KICKED,
                    'data': None,
                    'message': '账号已下线',
                }, status=401)
        except Exception:
            return JsonResponse({
                'code': ErrorCode.TOKEN_EXPIRED,
                'data': None,
                'message': 'Token已过期，请重新登录',
            }, status=401)

        return self.get_response(request)
