""" Pdf Signals config """
#pylint: disable= import-outside-toplevel

from django.apps import AppConfig
from django.db.models.signals import post_delete, post_save, pre_save, post_migrate

class PdfConfig(AppConfig):
    """ Signal configuration """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'book'

    def ready(self):
        from book import signals
        from book.models import Book, Author, Genre

        pre_save.connect(signals.generate_slug, sender=Book, weak=False)

        # post_save.connect(signals.normalize_uploaded_pdf, sender=Book, weak=False)
        post_save.connect(signals.generate_cover, sender=Book, weak=False)

        post_delete.connect(signals.delete_book_cover, sender=Book, weak=False)
        post_delete.connect(signals.delete_book, sender=Book, weak=False)
        post_delete.connect(signals.delete_author_picture, sender=Author, weak=False)
        post_delete.connect(signals.delete_genre_media, sender=Genre, weak=False)

        post_migrate.connect(signals.ensure_uncategorized_genre, sender=self, weak=False)