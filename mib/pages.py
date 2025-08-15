# pages.py
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from django.db.models.functions import TruncDate

class DatePagination(PageNumberPagination):
    page_size = 1  # one date per page

    def paginate_queryset(self, queryset, request, view=None):
        # Get distinct dates, newest first
        self.dates = list(
            queryset
            .annotate(date_only=TruncDate('date'))
            .values_list('date_only', flat=True)
            .distinct()
            .order_by('-date_only')  # newest first
        )

        # Use parent paginator to paginate dates list
        page = super().paginate_queryset(self.dates, request, view)
        return page

    def get_paginated_response(self, data):
        return Response({
            'count': len(self.dates),
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })
