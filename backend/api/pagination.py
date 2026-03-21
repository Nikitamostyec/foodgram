from rest_framework.pagination import PageNumberPagination

from backend.constants import PAGE_SIZE


class Pagination(PageNumberPagination):
    """пагинация."""

    page_size = PAGE_SIZE
    page_size_query_param = 'limit'
