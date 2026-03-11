""" Pdf Signals """
# pylint: disable=broad-exception-caught, logging-fstring-interpolation

import logging
import os
import uuid

from io import BytesIO
from django.core.files.base import ContentFile
from django.utils.text import slugify
from pdf2image import convert_from_path
from pdf2image.exceptions import PDFInfoNotInstalledError, PDFPageCountError

# from .utils import ghostscript_available, contains_jpx, normalize_pdf
# from PIL import Image

logger = logging.getLogger(__name__)

def ensure_uncategorized_genre(sender, **kwargs):
    if sender.name == "book":
        from book.models import Genre
        Genre.objects.get_or_create(
            id=1,
            defaults={
                "name": "Uncategorized",
                "slug": "uncategorized",
                "is_active": False,
            }
        )

def generate_slug(instance, **_):
    """ generate an slug for the Book model"""
    if not instance.slug:
        uu_id = str(uuid.uuid4())
        instance.slug = slugify(f"{instance.title}{uu_id[:8]}")

# def normalize_uploaded_pdf(sender, instance, created, **kwargs):
#     """ 
#         Focused in the issue caused by pdf's with format JPEG2000 (JPX)
#         Which is not compatible with the library (reader) used in the client
#     """
#     if created and instance.book:
#         if ghostscript_available():
#             if contains_jpx():
#                 normalize_pdf(instance.book.path)
#             else:
#                 logger.error("Conversion not neccesary.")
#         else:
#             logger.error("Ghostscript not installed, skipping conversion")

def generate_cover(instance, **_):
    """Front page generator for Books, takes the first page of the Book"""
    if not instance.cover:
        try:
            if not instance.book:
                logger.warning(f"No book file attached to {instance.title}")
                return

            if not os.path.exists(instance.book.path):
                raise FileNotFoundError(f"File not found: {instance.book.path}")

            if not instance.book.path.lower().endswith('.pdf'):
                raise ValueError(f"File is not a PDF: {instance.book.path}")

            images = convert_from_path(
                instance.book.path,
                first_page=1,
                last_page=1,
                poppler_path=r'C:\poppler\poppler-24.08.0\Library\bin'
            )

            if images:
                img = images[0]
                img = img.resize((320, 400))

                image_io = BytesIO()
                img.save(image_io, format="JPEG", quality=85)
                image_file = ContentFile(image_io.getvalue())

                safe_title = "".join(
                    c for c in instance.title if c.isalnum() or c in (' ', '-', '_')
                ).rstrip().replace("&", "and")
                filename = f"{safe_title}_cover.jpg"

                instance.cover.save(filename, image_file)
                logger.info(f"Successfully generated cover for {instance.title}")

        except PDFPageCountError as e:
            logger.error(f"PDF page count error for {instance.title}: {e}")

        except PDFInfoNotInstalledError as e:
            logger.error(f"Poppler not installed properly: {e}")

        except FileNotFoundError as e:
            logger.error(f"File not found: {e}")

        except ValueError as e:
            logger.error(f"Invalid file type: {e}")

        except Exception as e:
            logger.error(f"Unexpected error processing {instance.title}: {e}")


def delete_book(instance, **_):
    """ delete the book file if instance deleted """
    if instance.book and instance.book.name:
        instance.book.delete(save=False)
        
def delete_book_cover(instance, **_):
    """ delete book front image if instance deleted """
    if instance.cover:
        instance.cover.delete(save=False)

def delete_author_picture(instance, **_):
    """ delete the author picture file if instance deleted """
    if instance.picture:
        instance.picture.delete(save=False)

def delete_genre_media(instance, **_):
    """ delete the genre media files if instance deleted """
    if instance.picture:
        instance.picture.delete(save=False)
    if instance.banner:
        instance.banner.delete(save=False)

# Unused book image based functionality, it was supposed to work with internet archive bookreader
# but this tool is not currently in use.

# @receiver(post_save, sender=Book)
# def pdf_to_images(instance):
#     """
#     Converts a PDF book to images and saves them in a directory.
#     Works for both new and existing books.
#     """
#     # Check if the book file exists
#     if instance.book:
#         # Define the output directory relative to MEDIA_ROOT
#         output_dir = os.path.join('book_reader', f'{instance.title}_{instance.id}')
#         full_output_dir = os.path.join('media', output_dir)
#         page_number = 0

#         # Check if the book file has changed or if the images directory doesn't exist
#         if not instance.book_images_dir or not os.path.exists(full_output_dir):
#             # Create the directory if it doesn't exist
#             os.makedirs(full_output_dir, exist_ok=True)

#             # Convert PDF to images
#             images = convert_from_path(instance.book.path, dpi=150)
#             for i, image in enumerate(images):
#                 page_number += 1

#                 # Resize the image
#                 width, height = image.size
#                 new_width = 1200
#                 new_height = int((new_width / width) * height)
#                 resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

#                 # Save the image
#                 image_path = os.path.join(full_output_dir, f'page_{i + 1}.jpg')
#                 resized_image.save(image_path, 'JPEG', quality=75, optimize=True)

#             # Debug statement
#             print(f"Total pages processed: {page_number}")

#             # Update the instance fields without triggering post_save again
#             Book.objects.filter(id=instance.id).update(
#                 book_images_dir=output_dir,
#                 page_number=page_number
#             )

# Epub to pdf signal supposed to work to transform uploads to the correct extensions
# Retired because the tool (calibre), doesn't meet the requirements to of a light deployment

# def epub_to_pdf(instance, created, **_):
#     """Convert .epub files to PDF and generate cover"""

#     if not created or not instance.book:
#         return

#     path = instance.book.path
#     base, ext = os.path.splitext(path)

#     if ext.lower() == ".pdf":
#         generate_cover(instance)
#         return

#     if ext.lower() == ".epub":
#         output_path = base + ".pdf"

#         try:
#             result = subprocess.run([
#                 "ebook-convert",
#                 path,
#                 output_path
#             ], check=True, capture_output=True, text=True, timeout=300)

#             if result.returncode == 0:
#                 instance.book.name = os.path.relpath(output_path, settings.MEDIA_ROOT)
#                 instance.save(update_fields=['book'])

#                 generate_cover(instance)

#                 # Remove original EPUB file
#                 if os.path.exists(path):
#                     os.remove(path)
#                     logger.info(f"Successfully converted {path} to PDF and removed original")
#             else:
#                 logger.error(f"ebook-convert failed with return code {result.returncode}")

#         except subprocess.CalledProcessError as e:
#             logger.error(f"Conversion failed for {instance.title}: {e}")
#             if e.stderr:
#                 logger.error(f"Error details: {e.stderr}")

#         except subprocess.TimeoutExpired:
#             logger.error(f"Conversion timeout for {instance.title}")

#         except FileNotFoundError:
#             logger.error("ebook-convert not found. Is Calibre installed?")

