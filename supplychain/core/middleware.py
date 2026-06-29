from django.utils import timezone
from .models import UserProfile

class ActiveUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # Update last_seen in UserProfile
            try:
                profile = request.user.profile
            except UserProfile.DoesNotExist:
                profile = UserProfile.objects.create(user=request.user)
            
            profile.last_seen = timezone.now()
            profile.save(update_fields=['last_seen'])

        response = self.get_response(request)
        return response
