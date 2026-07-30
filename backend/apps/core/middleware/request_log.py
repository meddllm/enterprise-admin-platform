import time
import json
import logging
from io import BytesIO

logger = logging.getLogger('apps')

SENSITIVE_FIELDS = {
    'password', 'old_password', 'new_password', 'confirm_password',
    'token', 'refresh', 'access', 'secret', 'code'
}


class RequestLogMiddleware:
    """记录所有 API 请求日志（路径、耗时、用户ID、IP、脱敏参数）"""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()

        # 读取并缓存请求体（允许后续中间件/视图再次读取）
        body_raw = request.body  # 触发缓存，Django 会将 _stream 读入 _body
        body_str = body_raw.decode('utf-8', errors='replace') if body_raw else ''

        response = self.get_response(request)
        duration_ms = int((time.time() - start_time) * 1000)

        # 获取用户标识
        user_id = getattr(request, 'user_id', None)
        if not user_id and hasattr(request, 'user') and request.user and request.user.is_authenticated:
            user_id = request.user.id

        # 脱敏请求体
        body = {}
        if request.method in ('POST', 'PUT', 'PATCH') and body_str:
            try:
                body = json.loads(body_str)
                for key in body:
                    if key.lower() in SENSITIVE_FIELDS:
                        body[key] = '***'
            except (json.JSONDecodeError, UnicodeDecodeError):
                body = {}

        # 脱敏查询参数
        query_params = dict(request.GET.items())
        for key in query_params:
            if key.lower() in SENSITIVE_FIELDS:
                query_params[key] = '***'

        logger.info(
            f'[{request.method}] {request.path} '
            f'| user={user_id} | ip={self._get_ip(request)} '
            f'| duration={duration_ms}ms'
        )

        return response

    def _get_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '')
