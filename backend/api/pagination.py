from rest_framework.pagination import PageNumberPagination

from constants import PAGE_SIZE


class Pagination(PageNumberPagination):
    """Пагинация списков с параметром limit."""

    page_size = PAGE_SIZE
    page_size_query_param = 'limit'
