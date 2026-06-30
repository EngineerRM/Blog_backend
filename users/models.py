import secrets

from django.contrib.auth.models import AbstractUser
from django.db import models


def generate_token() -> str:
    # 256 random characters (alphanumeric), as required by the spec
    return secrets.token_urlsafe(192)[:256].ljust(256, "x")


class User(AbstractUser):
    auth_token = models.CharField(max_length=256, unique=True, blank=True, null=True)

    def regenerate_token(self) -> str:
        self.auth_token = generate_token()
        self.save(update_fields=["auth_token"])
        return self.auth_token

    def __str__(self):
        return self.username
