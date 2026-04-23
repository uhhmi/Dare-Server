""" Book Module Admin"""

from django.contrib import admin

from .models import Author, Book, CollectedBook, Genre, Format, Theme, Language

# Register your models here.

@admin.register(Book)
class BookAdmin (admin.ModelAdmin):
    """ Book Admin Manager"""
    list_display = ("title", "release", "status", "edition")

@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ("language",)

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")

@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    
@admin.register(Format)
class FormatAdmin(admin.ModelAdmin):
    list_display = ("name","slug", "is_active")

@admin.register(Author)
class AuthorAdmin (admin.ModelAdmin):
    list_display = ("name", "slug", "nationality")

@admin.register(CollectedBook)
class CollectedBookAdmin (admin.ModelAdmin):
    list_display = ("user", "book", "date_collected")
