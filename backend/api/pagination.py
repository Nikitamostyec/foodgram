from rest_framework.pagination import PageNumberPagination

from constants import PAGE_SIZE


class CustomPagination(PageNumberPagination):
    """пагинация."""

    page_size = PAGE_SIZE
    page_size_query_param = 'limit'


Pagination = CustomPagination
