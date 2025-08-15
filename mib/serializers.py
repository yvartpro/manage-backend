from rest_framework import serializers
from .models import *


class LogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Log
        fields = ['id', 'label', 'type', 'amount', 'date']

# Serializer for grouping logs per date and including solde
class DailyLogSerializer(serializers.Serializer):
    date = serializers.DateField()
    solde = serializers.DecimalField(max_digits=10, decimal_places=2)
    logs = LogSerializer(many=True)


