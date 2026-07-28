from rest_framework.response import Response
from .error_codes import ErrorCode


class ApiResponse:
    @staticmethod
    def success(data=None, message='操作成功'):
        return Response({
            'code': ErrorCode.SUCCESS,
            'data': data,
            'message': message,
        })

    @staticmethod
    def error(code, message, data=None, http_code=200):
        return Response({
            'code': code,
            'data': data,
            'message': message,
        }, status=http_code)
