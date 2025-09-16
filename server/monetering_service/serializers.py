from rest_framework import serializers
from .models import MonitoredEndpoint, EndpointLog

class MonitoredEndpointSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonitoredEndpoint
        fields = ['id', 'name', 'url', 'method', 'interval', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at', 'user']
        
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class EndpointLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = EndpointLog
        fields = ['id', 'status_code', 'response_time', 'checked_at', 'success']
        read_only_fields = ['id', 'status_code', 'response_time', 'checked_at', 'success']
