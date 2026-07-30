from rest_framework.pagination import PageNumberPagination
from .response import ApiResponse


class StandardPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    page_query_param = 'page'

    def get_paginated_response(self, data):
        return ApiResponse.success({
            'total': self.page.paginator.count,
            'count': self.page.paginator.count,
            'results': data,
        })
