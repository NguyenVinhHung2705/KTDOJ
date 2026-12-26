from django.db import models
from django.contrib.auth.models import User


class Team(models.Model):
    name = models.CharField(max_length=64, unique=True)
    owner = models.ForeignKey(User, on_delete=models.PROTECT)
    members = models.ManyToManyField(User, related_name="teams")
    invitations = models.ManyToManyField(User, related_name="invitations", blank=True)

    def __str__(self):
        return self.name
