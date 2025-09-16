from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MonitoredEndpointViewSet, EndpointLogViewSet, AllLogsView, test_email

router = DefaultRouter()
router.register(r'endpoints', MonitoredEndpointViewSet, basename='endpoint')
router.register(r'endpoints/(?P<endpoint_pk>[^/.]+)/logs', EndpointLogViewSet, basename='endpoint-log')

urlpatterns = [
    path('', include(router.urls)),
    path('all-logs/', AllLogsView.as_view(), name='all-logs'),
    path('test-email/', test_email, name='test-email'),
]
