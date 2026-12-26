from django.db import models
from django.contrib.auth.models import User


class Comment(models.Model):
    problem = models.ForeignKey("problems.Problem", on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(max_length=1500)
    created = models.DateTimeField(auto_now_add=True)
    hidden = models.BooleanField(default=False)
