from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailOrUsernameBackend(ModelBackend):
    """Позволяет входить по email или по username."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        user_model = get_user_model()
        login = username
        if login is None:
            login = kwargs.get('email') or kwargs.get('username')
        if login is None or password is None:
            return None

        user = None
        try:
            user = user_model._default_manager.get(email=login)
        except user_model.DoesNotExist:
            try:
                user = user_model._default_manager.get(username=login)
            except user_model.DoesNotExist:
                user_model().set_password(password)
                return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
