import traceback
from django.conf import settings
from django.http import JsonResponse
from apps.core.error_codes import ErrorCode


class ExceptionHandlerMiddleware:
    """兜底捕获所有未处理异常，返回统一格式 JSON"""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        error_data = {
            'code': ErrorCode.INTERNAL_ERROR,
            'data': None,
            'message': '系统内部错误',
        }
        if settings.DEBUG:
            error_data['traceback'] = traceback.format_exc()
        return JsonResponse(error_data, status=500)
