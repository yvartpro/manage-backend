# views.py
from rest_framework import viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from .models import *
from .serializers import *


class OneDayPerPagePagination(PageNumberPagination):
    page_size = 1  # one day per page

class LogViewSet(viewsets.ModelViewSet):
    queryset = Log.objects.all().order_by('date')  # ascending for solde calculation
    serializer_class = LogSerializer
    pagination_class = OneDayPerPagePagination

    def list(self, request, *args, **kwargs):
        all_logs = list(self.get_queryset())
        if not all_logs:
            return Response({"count": 0, "next": None, "previous": None, "results": []})

        # Group logs by date
        logs_by_date = {}
        for log in all_logs:
            date_str = log.date.date().isoformat()
            if date_str not in logs_by_date:
                logs_by_date[date_str] = []
            logs_by_date[date_str].append(log)

        # Sort dates newest first
        sorted_dates = sorted(logs_by_date.keys(), reverse=True)

        # Build list with cumulative solde
        running_solde = 0
        daily_data = []
        for date_key in sorted_dates[::-1]:  # oldest first for calculation
            day_logs = logs_by_date[date_key]
            # Calculate solde for this day
            for log in day_logs:
                amt = int(log.amount)
                if log.type == "ENTREE":
                    running_solde += amt
                else:
                    running_solde -= amt
            daily_data.append({
                "date": date_key,
                "solde": running_solde,
                "logs": LogSerializer(day_logs, many=True).data
            })

        # Reverse back to newest first for response
        daily_data.reverse()

        # Paginate daily_data
        page = self.paginate_queryset(daily_data)
        if page is not None:
            return self.get_paginated_response(page)

        return Response(daily_data)
