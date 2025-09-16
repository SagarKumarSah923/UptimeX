from django.contrib import admin
from .models import MonitoredEndpoint, EndpointLog

# Register your models here.

@admin.register(MonitoredEndpoint)
class MonitoredEndpointAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'method', 'interval', 'is_active', 'is_failing', 'user')
    list_filter = ('method', 'interval', 'is_active', 'is_failing')
    search_fields = ('name', 'url')
    list_editable = ('is_active',)
    actions = ['mark_as_failing', 'mark_as_working']
    
    @admin.action(description='Mark selected as failing')
    def mark_as_failing(self, request, queryset):
        queryset.update(is_failing=True)
    
    @admin.action(description='Mark selected as working')
    def mark_as_working(self, request, queryset):
        queryset.update(is_failing=False)

@admin.register(EndpointLog)
class EndpointLogAdmin(admin.ModelAdmin):
    list_display = ('endpoint', 'status_code', 'response_time', 'checked_at', 'success')
    list_filter = ('status_code', 'success', 'endpoint__is_failing')
    search_fields = ('endpoint__name', 'endpoint__url')
    readonly_fields = ('checked_at',)
