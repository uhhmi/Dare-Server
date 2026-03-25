from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify
from .validators import detect_jpx

# Create your models here.

class Language (models.Model):  

    options = {
        ("español", "Español"),
        ("english", "English"),
    }

    language = models.CharField(max_length=155, choices=options, unique=True)
    slug = models.SlugField(unique=True, editable=False)

    def save(self, *args, **kwargs):
        """ Converts language into a valid slug"""
        if not self.slug:
            self.slug = slugify(self.language)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return str(self.language)

# upload_to helper
def genre_upload_to(instance, filename):
    if not instance.slug:
        # temporary fallback only during first save
        return f"genre/{slugify(instance.name)}/{filename}"
    return f"genre/{instance.slug}/{filename}"

class Genre (models.Model):

    name = models.CharField(max_length=40, unique=True)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True, editable=False, db_index=True)
    is_active = models.BooleanField(default=True)
    picture = models.ImageField(upload_to=genre_upload_to,blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"]),
        ])
    picture_title = models.CharField(max_length=250, blank=True)
    picture_author = models.CharField(max_length=250, blank=True)
    picture_source = models.CharField(max_length=250, blank=True)
    picture_license = models.CharField(max_length=250, blank=True)
    picture_license_url = models.URLField(max_length=450, blank=True)
    picture_extra_data = models.CharField(max_length=250, blank=True)
    banner = models.ImageField(upload_to=genre_upload_to,blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"]),
        ])
    banner_title = models.CharField(max_length=250, blank=True)
    banner_author = models.CharField(max_length=250, blank=True)
    banner_source = models.CharField(max_length=250, blank=True)
    banner_license = models.CharField(max_length=250, blank=True)
    banner_license_url = models.URLField(max_length=450, blank=True)
    banner_extra_data = models.CharField(max_length=250, blank=True)

    class Meta:
        verbose_name = 'Genre'
        verbose_name_plural = 'Genres'
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.id == 1:
            raise ValueError("You cannot delete the Uncategorized genre.")
        super().delete(*args, **kwargs)

    @property
    def is_uncategorized(self):
        return self.id == 1

    def __str__(self) -> str:
        return str(self.name)

class Author (models.Model): 
    
    author = models.CharField(max_length=255)
    context = models.TextField()
    picture = models.ImageField(upload_to="author_pictures/",blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"]),
        ])
    slug = models.SlugField(unique=True, editable=False)
    birth_date = models.CharField(max_length=75, blank=True)
    death_date = models.CharField(max_length=75, blank=True)
    nationality = models.CharField(max_length=125, blank=True)
    notable_genres = models.ManyToManyField(Genre, blank=True)

    def save(self, *args, **kwargs):
        """ Converts author into a valid slug"""
        if not self.slug:
            self.slug = slugify(self.author)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return str(self.author)

# upload_to helpers
def book_upload_to(instance, filename):
    if instance.author and instance.author.slug:
        return f"books/{instance.author.slug}/{filename}"
    return f"books/unknown/{filename}"

def book_cover_upload_to(instance, filename):
    if instance.author and instance.author.slug:
        return f"book_covers/{instance.author.slug}/{filename}"
    return f"book_covers/unknown/{filename}"

class Book (models.Model):

    STATUS_OPTIONS = {
        ("draft", "Draft"),
        ("available", "Available"),
        ("restricted", "Restricted"),
        ("external", "External"),
        ("missing", "Missing")
    }

    LICENSE_TYPE_OPTIONS = {
        ("public_domain", "Public Domain"),
        ("copyrighted", "Copyrighted"),
        ("restricted", "Restricted"),
        ("unknown", "Unknown")
    }

    SOURCE_OPTIONS = {
        ('project_gutenberg', 'Project Gutenberg'),
        ('internet_archive', 'Internet Archive'),
        ('bne', 'Biblioteca Digital Hispánica'),
        ('otros', 'Otras fuentes')
    }

    title = models.CharField(max_length=155, unique=True)
    excerpt = models.TextField()
    edition = models.CharField(max_length=255)
    release = models.PositiveIntegerField()
    license = models.CharField(max_length=500, blank=True)
    license_type = models.CharField(max_length=70, choices=LICENSE_TYPE_OPTIONS, default="unknown")
    source = models.CharField(max_length=255, blank=True, choices=SOURCE_OPTIONS)
    source_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="Full source website URL"
    )
    book = models.FileField(
        upload_to=book_upload_to,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"]), detect_jpx]
    )
    cover = models.ImageField(
        upload_to=book_cover_upload_to,
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"]),]
    )
    slug = models.SlugField(max_length=200, unique=True, editable=False)
    status = models.CharField(max_length=50, choices=STATUS_OPTIONS, default="draft")
    author = models.ForeignKey(Author, on_delete=models.PROTECT)
    language = models.ForeignKey(Language, on_delete=models.PROTECT)
    main_genre = models.ForeignKey(Genre,
        related_name="principal_books",
        on_delete=models.SET_DEFAULT,
        default=1
    )
    genres = models.ManyToManyField(Genre, related_name="secondary_books", blank=True)

    def __str__(self):
        return str(self.title)

class CollectedBook(models.Model):
    """Users Collected Books"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    book = models.ForeignKey(Book,on_delete=models.CASCADE)
    date_collected = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.book} Collected by: {self.user}"
