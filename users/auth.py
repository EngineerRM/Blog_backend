import logging

from ninja.security import HttpBearer

from .models import User

logger = logging.getLogger("blog")


class TokenAuth(HttpBearer):
    """Custom 256-char token authentication.

    Accepts the token either as a Bearer header (Authorization: Bearer <token>)
    or as `auth_token` in the request body/query (handled in views as fallback).
    """

    def authenticate(self, request, token):
        try:
            user = User.objects.get(auth_token=token, is_active=True)
            request.auth_user = user
            return user
        except User.DoesNotExist:
            logger.warning("Failed authentication attempt with invalid token")
            return None


token_auth = TokenAuth()
