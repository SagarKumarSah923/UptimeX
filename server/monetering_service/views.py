from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action, api_view
from .models import MonitoredEndpoint, EndpointLog
from .serializers import MonitoredEndpointSerializer, EndpointLogSerializer
import requests
import time
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from auth_service.utils import send_email
from django.conf import settings

# Create your views here.

class MonitoredEndpointViewSet(viewsets.ModelViewSet):
    serializer_class = MonitoredEndpointSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return MonitoredEndpoint.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        endpoint = self.get_object()
        try:
            start_time = time.time()
            response = requests.request(
                method=endpoint.method,
                url=endpoint.url,
                headers={'Authorization': f"Bearer {request.auth}"} if request.auth else {},
                timeout=10
            )
            response_time = time.time() - start_time
            
            log = EndpointLog.objects.create(
                endpoint=endpoint,
                status_code=response.status_code,
                response_time=response_time,
                success=200 <= response.status_code < 300,
                response_data=response.text
            )
            
            return Response({
                'status': 'success',
                'status_code': response.status_code,
                'response_time': response_time,
                'checked_at': timezone.now()
            })
        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class EndpointLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EndpointLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        endpoint_id = self.kwargs.get('endpoint_pk')
        endpoint = get_object_or_404(MonitoredEndpoint, id=endpoint_id, user=self.request.user)
        return EndpointLog.objects.filter(endpoint=endpoint).order_by('-checked_at')

class AllLogsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        endpoints = MonitoredEndpoint.objects.filter(user=request.user)
        logs = EndpointLog.objects.filter(endpoint__in=endpoints).order_by('-checked_at')
        serializer = EndpointLogSerializer(logs, many=True)
        return Response(serializer.data)

@api_view(['POST'])
def test_email(request):
    """
    Test email sending functionality
    """
    try:
        send_email(
            subject="Test Email from UptimeX",
            html_message="<h1>This is a test email</h1><p>If you received this, email sending is working properly.</p>",
            to_email=[request.user.email],
            from_email=settings.DEFAULT_FROM_EMAIL
        )
        return Response({'status': 'success', 'message': 'Test email sent'})
    except Exception as e:
        return Response({'status': 'error', 'message': str(e)}, status=500)
