from django.contrib.auth.backends import BaseBackend
from .models import MEM_usersn

class CustomAuthBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            # Find the user in your custom user model/table
            user = MEM_usersn.objects.get(MAV_username=username)
            
            # Verify the password
            if user.check_password(password):
                return user
        except MEM_usersn.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            # Retrieve the user from your custom user model/table
            return MEM_usersn.objects.get(pk=user_id)
        except MEM_usersn.DoesNotExist:
            return None
