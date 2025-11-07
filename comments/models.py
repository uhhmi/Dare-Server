""" Collection and user records models. """
from django.conf import settings
from django.db import models

from book.models import CollectedBook


class BaseComments(models.Model):
    """Base comment model"""
    paragraph = models.TextField(blank=True, null=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)

    class Meta:
        """..."""
        abstract = True

class PersonalComment(BaseComments):
    """Personal comments model"""

    PIN_TYPES = {
        ("home", "Home"),
        ("cactus", "Cactus"),
        ("orange", "Orange"),
        ("cheese", "Cheese"),
        ("strawberry", "Strawberry"),
        ("female", "Female"),
        ("fish", "Fish"),
        ("male", "Male"),
        ("purple", "Purple"),
        ("golden", "Golden"),
        ("default", "Default")
    }

    title = models.CharField(max_length=55)
    subtitle = models.CharField(max_length=75, blank=True, null=True)
    pin = models.CharField(max_length=50, choices=PIN_TYPES, default="default")
    book = models.ForeignKey(CollectedBook, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.author}, {self.book} comment"
