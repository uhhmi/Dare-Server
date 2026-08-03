from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify
from .validators import detect_jpx

# Create your models here.

STATUS_OPTIONS = [
        ("draft", "Draft"),
        ("available", "Available"),
        ("restricted", "Restricted"),
        ("external", "External"),
        ("missing", "Missing")
    ]

LICENSE_TYPE_OPTIONS = [
    ("public_domain", "Public Domain"),
    ("copyrighted", "Copyrighted"),
    ("restricted", "Restricted"),
    ("unknown", "Unknown")
]

SOURCE_OPTIONS = [
    ('project_gutenberg', 'Project Gutenberg'),
    ('internet_archive', 'Internet Archive'),
    ('bne', 'Biblioteca Digital Hispánica'),
    ('otros', 'Otras fuentes')
]

class Language (models.Model):  

    options = [
        ("español", "Español"),
        ("english", "English"),
    ]

    language = models.CharField(max_length=155, choices=options, unique=True)
    slug = models.SlugField(unique=True, editable=False)

    def save(self, *args, **kwargs):
        """ Converts language into a valid slug"""
        if not self.slug:
            self.slug = slugify(self.language)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return str(self.language)
    
# section: -- Categories --.
    
def categorizer_upload_to (instance, filename):
    """ Generic upload_to helper: Genre, Theme and Format. """
    model_name = instance._meta.model_name # genre, theme or format.
    slug = instance.slug or slugify(instance.name)

    return f"{model_name}/{slug}/{filename}"
    
class BaseCategorizer (models.Model):
    name = models.CharField(max_length=75, unique=True)
    name_es = models.CharField(max_length=75, blank=True)
    description = models.TextField(blank=True)
    slug = models.SlugField(unique=True, editable=False, db_index=True)
    is_active = models.BooleanField(default=True)
    picture = models.ImageField(upload_to=categorizer_upload_to, blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"]),
        ])
    picture_title = models.CharField(max_length=250, blank=True)
    picture_author = models.CharField(max_length=250, blank=True)
    picture_source = models.CharField(max_length=250, blank=True)
    picture_license = models.CharField(max_length=250, blank=True)
    picture_license_url = models.URLField(max_length=450, blank=True)
    picture_extra_data = models.CharField(max_length=250, blank=True)
    banner = models.ImageField(upload_to=categorizer_upload_to, blank=True,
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
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return str(self.name)
    
class BaseAlias(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        abstract = True    

class Genre (BaseCategorizer):

    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="subgenres"
    )
    related_genres = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=True
    )

    class Meta:
        verbose_name = 'Genre'
        verbose_name_plural = 'Genres'

    def delete(self, *args, **kwargs):
        if self.id == 1:
            raise ValueError("You cannot delete the Uncategorized genre.")
        super().delete(*args, **kwargs)

    @property
    def is_uncategorized(self):
        return self.id == 1

class GenreAlias(BaseAlias):
    genre = models.ForeignKey(
        Genre,
        related_name="aliases",
        on_delete=models.CASCADE
    )

class Theme (BaseCategorizer):
    class Meta:
        verbose_name = 'Theme'
        verbose_name_plural = 'Themes'

class ThemeAlias(BaseAlias):
    theme = models.ForeignKey(
        Theme,
        related_name="aliases",
        on_delete=models.CASCADE
    )

class Format (BaseCategorizer):
    class Meta:
        verbose_name = 'Format'
        verbose_name_plural = 'Formats'

class FormatAlias(BaseAlias):
    format = models.ForeignKey(
        Format,
        related_name="aliases",
        on_delete=models.CASCADE
    )

# section: -- Author --.

class Author (models.Model): 
    
    name = models.CharField(max_length=255)
    context = models.TextField()
    picture = models.ImageField(upload_to="author_pictures/",
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png"]),
        ])
    slug = models.SlugField(unique=True, editable=False)
    birth_date = models.CharField(max_length=75)
    death_date = models.CharField(max_length=75)
    nationality = models.CharField(max_length=125)
    notable_genres = models.ManyToManyField(Genre)
    notable_themes = models.ManyToManyField(Theme)

    def save(self, *args, **kwargs):
        """ Converts author into a valid slug"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return str(self.name)
    
# section: -- Books & Poems --.

# upload_to books helpers.
def book_upload_to(instance, filename):
    if instance.author and instance.author.slug:
        return f"books/{instance.author.slug}/{filename}"
    return f"books/unknown/{filename}"

def book_cover_upload_to(instance, filename):
    if instance.author and instance.author.slug:
        return f"book_covers/{instance.author.slug}/{filename}"
    return f"book_covers/unknown/{filename}"

class Book (models.Model):
    title = models.CharField(max_length=155, unique=True)
    excerpt = models.TextField()
    edition = models.CharField(max_length=255)
    release = models.PositiveIntegerField()
    release_date = models.CharField(max_length=70, blank=True)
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
    author = models.ForeignKey(Author,
        related_name="books", 
        on_delete=models.PROTECT
    )
    language = models.ForeignKey(Language, on_delete=models.PROTECT)
    format = models.ForeignKey(Format, on_delete=models.PROTECT)
    main_genre = models.ForeignKey(Genre,
        null=False,
        blank=False,
        related_name="principal_books",
        on_delete=models.SET_DEFAULT,
        default=1
    )
    genres = models.ManyToManyField(Genre, related_name="books_from_genre")
    themes = models.ManyToManyField(Theme, related_name="books_from_theme")
    related_books = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=True
    )

    def __str__(self):
        return str(self.title)
    
# Format Poem getter.
def get_default_format():
    try:
        return Format.objects.get(name="Poetry").id
    except Format.DoesNotExist:
        first = Format.objects.first()
        return first.id if first else None
 
class Poem (models.Model):
    title = models.CharField(max_length=155, unique=True)
    poem = models.TextField()
    release = models.PositiveIntegerField()
    release_date = models.CharField(max_length=70, blank=True)
    slug = models.SlugField(max_length=200, unique=True, editable=False)
    status = models.CharField(max_length=50, choices=STATUS_OPTIONS, default="draft")
    author = models.ForeignKey(Author, on_delete=models.PROTECT)
    language = models.ForeignKey(Language, on_delete=models.PROTECT)
    format = models.ForeignKey(Format, default=get_default_format, on_delete=models.PROTECT)
    themes = models.ManyToManyField(Theme, related_name="poems_from_theme")
    related_poems = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=True
    )

    def __str__(self):
        return str(self.title)

class CollectedBook(models.Model):
    """Users Collected Books"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    book = models.ForeignKey(Book,on_delete=models.CASCADE)
    date_collected = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.book} Collected by: {self.user}"
