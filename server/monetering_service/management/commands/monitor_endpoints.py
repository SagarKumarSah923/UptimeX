from django.core.management.base import BaseCommand
from ...models import MonitoredEndpoint, EndpointLog
from auth_service.utils import send_email
from django.template.loader import render_to_string
from django.conf import settings
from datetime import timedelta
from django.utils import timezone
import requests
import time

class Command(BaseCommand):
    help = 'Checks all active endpoints at their configured intervals'
    
    def handle(self, *args, **options):
        self.stdout.write(f"[{timezone.now()}] Starting monitoring service")
        
        while True:
            start_cycle = time.time()
            endpoints = MonitoredEndpoint.objects.filter(is_active=True)
            self.stdout.write(f"[{timezone.now()}] Found {len(endpoints)} active endpoints")
            
            # Track checked endpoints to avoid duplicates
            checked_endpoints = set()
            
            for endpoint in endpoints:
                if endpoint.id not in checked_endpoints:
                    self.check_endpoint(endpoint)
                    checked_endpoints.add(endpoint.id)
            
            # Calculate remaining time until next cycle
            cycle_time = time.time() - start_cycle
            min_interval = min(e.interval for e in endpoints) if endpoints else 60
            sleep_time = max(0, min_interval - cycle_time)
            self.stdout.write(f"[{timezone.now()}] Completed cycle in {cycle_time:.2f}s, sleeping for {sleep_time:.2f}s")
            time.sleep(sleep_time)
    
    def check_endpoint(self, endpoint):
        self.stdout.write(f"[{timezone.now()}] Checking {endpoint.name} ({endpoint.url})")
        try:
            start_time = time.time()
            response = requests.request(
                method=endpoint.method,
                url=endpoint.url,
                timeout=10
            )
            response_time = time.time() - start_time
            success = 200 <= response.status_code < 300
            
            log = EndpointLog.objects.create(
                endpoint=endpoint,
                status_code=response.status_code,
                response_time=response_time,
                success=success,
                response_data=response.text
            )
            
            # Update endpoint failing state
            endpoint.is_failing = not success
            endpoint.save()
            
            if not success and self.should_send_alert(endpoint):
                self.send_failure_email(endpoint, log)
                
            self.stdout.write(f"[{timezone.now()}] {'Success' if success else 'Failure'} - {endpoint.name} ({response.status_code})")
            
        except Exception as e:
            log = EndpointLog.objects.create(
                endpoint=endpoint,
                status_code=0,
                response_time=0,
                success=False,
                response_data=str(e)
            )
            
            # Update endpoint failing state
            endpoint.is_failing = True
            endpoint.save()
            
            if self.should_send_alert(endpoint):
                self.send_failure_email(endpoint, log)
                
            self.stdout.write(f"[{timezone.now()}] Error checking {endpoint.name}: {str(e)}")
    
    def should_send_alert(self, endpoint):
        # Don't send alert if we already sent one in the last hour
        last_alert = EndpointLog.objects.filter(
            endpoint=endpoint,
            success=False,
            checked_at__gte=timezone.now() - timedelta(hours=1)
        ).exists()
        
        return not last_alert
    
    def send_failure_email(self, endpoint, log):
        subject = f"API Monitoring Alert: {endpoint.name} failed"
        context = {
            'endpoint': endpoint,
            'log': log,
            'frontend_url': settings.FRONTEND_URL
        }
        html_message = render_to_string('monitoring/alert_email.html', context)
        
        self.stdout.write(f"[{timezone.now()}] Preparing to send alert for {endpoint.name} to {endpoint.user.email}")
        
        try:
            from auth_service.utils import send_email
            send_email(
                subject=subject,
                html_message=html_message,
                to_email=[endpoint.user.email],
                from_email=settings.DEFAULT_FROM_EMAIL
            )
            self.stdout.write(f"[{timezone.now()}] Successfully sent alert email for {endpoint.name}")
            
            # Create a log entry about the sent email
            EndpointLog.objects.create(
                endpoint=endpoint,
                status_code=0,
                response_time=0,
                success=True,
                response_data=f"Alert email sent to {endpoint.user.email}"
            )
        except Exception as e:
            self.stdout.write(f"[{timezone.now()}] ERROR sending alert: {str(e)}")
            
            # Create a log entry about the failed email
            EndpointLog.objects.create(
                endpoint=endpoint,
                status_code=0,
                response_time=0,
                success=False,
                response_data=f"Failed to send alert email: {str(e)}"
            )
