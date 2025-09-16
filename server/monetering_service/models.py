from django.db import models
from auth_service.models import User

# Create your models here.

class MonitoredEndpoint(models.Model):
    INTERVAL_CHOICES = [
        (60, '1 minute'),
        (300, '5 minutes'),
        (600, '10 minutes'),
        (1800, '30 minutes'),
        (3600, '1 hour'),
    ]
    
    METHOD_CHOICES = [
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('DELETE', 'DELETE'),
        ('PATCH', 'PATCH'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    url = models.URLField(max_length=2000)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='GET')
    interval = models.IntegerField(choices=INTERVAL_CHOICES, default=300)
    is_active = models.BooleanField(default=True)
    is_failing = models.BooleanField(default=False, help_text='True if the endpoint is currently failing')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.url})"

class EndpointLog(models.Model):
    endpoint = models.ForeignKey(MonitoredEndpoint, on_delete=models.CASCADE)
    status_code = models.IntegerField()
    response_time = models.FloatField()  # in seconds
    checked_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField()
    response_data = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-checked_at']
    
    def __str__(self):
        return f"{self.endpoint.name} - {self.status_code} ({self.response_time}s)"
