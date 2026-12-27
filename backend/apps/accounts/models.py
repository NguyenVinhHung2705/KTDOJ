from uuid import uuid4

from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio = models.CharField(max_length=350, blank=True)

    def __str__(self):
        return self.user.username


class Avatar(models.Model):
    # Keep the image out of profile and ranking queries.
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    version = models.UUIDField(default=uuid4, unique=True, editable=False)
    image = models.BinaryField()

    @staticmethod
    def url_for(version):
        return reverse("avatar", args=[version]) if version else None


class PendingRegistration(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    email = models.EmailField(max_length=254)
    digest = models.CharField(max_length=64, unique=True)
    issued = models.DateTimeField()
    resends = models.JSONField(default=list)


class RegistrationWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    started = models.DateTimeField(db_index=True)
    attempts = models.PositiveIntegerField(default=0)
