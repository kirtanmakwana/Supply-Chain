import json
import urllib.request
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from .models import UserLoginHistory

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    # Get IP Address
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')

    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    # Try to get location from IP
    location = "Unknown"
    if ip and ip != '127.0.0.1':
        try:
            with urllib.request.urlopen(f'http://ip-api.com/json/{ip}?fields=status,country,city', timeout=2) as response:
                data = json.loads(response.read().decode())
                if data.get('status') == 'success':
                    location = f"{data.get('city', 'Unknown')}, {data.get('country', 'Unknown')}"
        except Exception:
            pass

    UserLoginHistory.objects.create(
        user=user,
        ip_address=ip,
        location=location,
        user_agent=user_agent
    )
