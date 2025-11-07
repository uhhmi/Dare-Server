"""..."""
from django.contrib import admin

from .models import PersonalComment


# Register your models here.
@admin.register(PersonalComment)
class PersonalCommentAdmin (admin.ModelAdmin):
    """..."""
    list_display = ("title", "author", "book")
