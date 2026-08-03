# from rest_framework.decorators import api_view, permission_classes

from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, DestroyAPIView

from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from users.authentications import CookieOAuth2Authentication, SoftCookieOAuth2Authentication

from django.db.models import Q, Case, When, Value, IntegerField
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from .serializers import simple, detail
from .models import Book, Author, CollectedBook, Genre, Theme, Format

class ListView (ListAPIView):
    authentication_classes = [SoftCookieOAuth2Authentication]
    queryset = Genre.objects.none()
    serializer_class = simple.BookSimpleSerializer

    def list(self, request, *args, **kwargs):
        
        genres = (Genre.objects.filter(slug__in=["tragedy", "comedy", "horror"]))

        data = []

        for genre in genres:
            books = Book.objects.filter(main_genre=genre)[:9]
            serializer = self.get_serializer(books, many=True)

            data.append({
                "genre_id": genre.id,
                "genre_name": genre.name,
                "genre_banner": genre.banner.url,
                "books": serializer.data
            })

        return Response(data)

class BookView (RetrieveAPIView):
    authentication_classes = [SoftCookieOAuth2Authentication]
    queryset = Book.objects.all()
    serializer_class = detail.BookSerializer
    lookup_field = "slug"

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

class AuthorView(RetrieveAPIView):
    queryset = Author.objects.all()
    serializer_class = detail.AuthorSerializer
    lookup_field = "slug"

class CategoryView(RetrieveAPIView):
    queryset = Genre.objects.none()
    lookup_field = "slug"

    SERIALIZER_MAP = {
        "genre": detail.GenreSerializer,
        "theme": detail.ThemeSerializer,
        "format": detail.FormatSerializer,
    }

    CATEGORY_QUERYSETS = [
        ("genre", Genre.objects.exclude(id__in=[1, 2])),
        ("theme", Theme.objects.all()),
        ("format", Format.objects.all()),
    ]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        return Response(serializer.data)
    
    def get_serializer_class(self):
        category_type = getattr(self, "category_type", None)
        serializer = self.SERIALIZER_MAP.get(category_type)

        if not serializer:
            raise NotFound("Invalid category type")

        return serializer

    def get_object(self):
        slug = self.kwargs.get("slug")

        for type_name, qs in self.CATEGORY_QUERYSETS:
            obj = qs.filter(slug=slug).first()
            if obj:
                self.category_type = type_name  # store for serializer
                return obj
        
        raise NotFound("Category not found")

class CategoriesView (ListAPIView):
    queryset = Genre.objects.none()
    serializer_class = simple.GenreSimpleSerializer

    def list(self, request, *args, **kwargs):

        ctx = self.get_serializer_context()
        limit = self.request.query_params.get("limit")

        try:
            limit = int(limit) if limit else None
        except ValueError:
            limit = None

        results = {
            "genres": [],
            "themes": [],
            "formats": []
        }
        if limit:

            genres_qs = Genre.objects.exclude(id__in=[1, 2]).order_by("name")[:limit]
            results["genres"] = simple.GenreSimpleSerializer(genres_qs, many=True, context=ctx).data

        else:
            genres_qs = Genre.objects.exclude(id__in=[1, 2]).order_by("name")
            themes_qs = Theme.objects.all().order_by("name")
            formats_qs = Format.objects.all().order_by("name")
            
            results["genres"] = simple.GenreSimpleSerializer(genres_qs, many=True, context=ctx).data
            results["themes"] = simple.ThemeSimpleSerializer(themes_qs, many=True, context=ctx).data
            results["formats"] = simple.FormatSimpleSerializer(formats_qs, many=True, context=ctx).data

        return Response(results)

# class BookByCategory (ListAPIView):
#     queryset = Book.objects.none()
#     serializer_class = serializers.BookSimpleSerializer

#     def get_queryset(self):
#         category = self.kwargs.get("slug")
        
#         queryset = Book.objects.filter(main_category_id=category)
#         return queryset


class SearchView (ListAPIView):
    """
        Return mixed items: books, authors and genres (maybe a whole array of categories LATER)
        in simple format, intended for searchbars.
    """
    serializer_class = detail.BookSerializer
    queryset = Book.objects.none()

    def ranked_search(self, queryset, field, search):

        model = queryset.model._meta.model_name

        match model:
            case "book":
                fields = [field, "author__name", "main_genre__name", "main_genre__name_es"]
            case "author":
                fields = [field, "books__title"]
            case "genre":
                fields = [field, "name_es", "principal_books__title"]
            case _:
                fields = [field]
   
        vector = SearchVector(*fields)
        query = SearchQuery(search)

        return (
            queryset
                .annotate(
                    rank=Case(
                        When(**{f"{field}__iexact": search}, then=Value(0)),
                        When(**{f"{field}__istartswith": search}, then=Value(1)),
                        default=Value(2),
                        output_field=IntegerField(),
                    )
                )
                .annotate(search_rank=SearchRank(vector, query))
                .filter(search_rank__gt=0)
                .distinct()
                .order_by("rank", "-search_rank")
        )
    
    def list(self, *args, **kwargs): 

        search = self.request.query_params.get("search")

        ctx = self.get_serializer_context()

        if search:
            
            book_qs = self.ranked_search(Book.objects.all(), "title", search)
            author_qs = self.ranked_search(Author.objects.all(), "name", search)
            genre_qs = self.ranked_search(Genre.objects.exclude(id__in=[1, 2]), "name", search)

            books = simple.BookSimpleSerializer(book_qs, many=True, context=ctx).data
            authors = simple.AuthorSimpleSerializer(author_qs, many=True, context=ctx).data
            genres = simple.GenreSimpleSerializer(genre_qs, many=True, context=ctx).data
        
            results = books + authors + genres

            results.sort(
                key=lambda item: (
                    item["rank"],
                    -item["search_rank"]
                )
            )

        return Response(results if search else [])
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context
    
class AuthorBooksView (ListAPIView):
    authentication_classes = [SoftCookieOAuth2Authentication]
    serializer_class = detail.BookSerializer
    queryset = Book.objects.none()

    def get_queryset(self):
        author_slug = self.kwargs.get("slug")
        return Book.objects.filter(author__slug=author_slug)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context
    
class CategoryBooksView (ListAPIView):
    authentication_classes = [SoftCookieOAuth2Authentication]
    serializer_class = detail.BookSerializer
    queryset = Book.objects.none()

    def get_queryset(self):
        category_slug = self.kwargs.get("slug")
        return Book.objects.filter(
            Q(main_genre__slug=category_slug) |
            Q(themes__slug=category_slug) |
            Q(genres__slug=category_slug) |
            Q(format__slug=category_slug)
        ).distinct()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

class CollectionView (CreateAPIView):
    """ Organize a collection of books based on what the user has saved. """
    authentication_classes = [CookieOAuth2Authentication]
    queryset = CollectedBook.objects.all()
    serializer_class = detail.CollectedBookSerializer

    def post(self, request, *args, **kwargs):
        user = request.user

        if user:
            request.data["user_id"] = user.pk

        response = super().post(request, *args, **kwargs)

        if response.status_code == 400:
            return Response({"error": "A error has ocurred"}, status=status.HTTP_400_BAD_REQUEST)
        return response

class DeleteFromCollectionView (DestroyAPIView):
    queryset = CollectedBook.objects.all()
    serializer_class = detail.CollectedBookSerializer
    authentication_classes = [CookieOAuth2Authentication]

    def get_object(self):
        user = self.request.user
        book_id = self.kwargs['book_id']

        if book_id and user.is_authenticated:
            return CollectedBook.objects.get(
                user_id=user,
                book_id=book_id
            )

class CollectedBooksView (ListAPIView):
    serializer_class = detail.CollectedBookSerializer
    authentication_classes = [CookieOAuth2Authentication]

    def get_queryset(self):
        """ returns queryset based on the books collected by the logged user """
        user = self.request.user
        if user.is_authenticated:
            return CollectedBook.objects.filter(user=user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

# Example of FBV.

# @api_view(http_method_names=["GET",])
# @permission_classes([permissions.DjangoModelPermissionsOrAnonReadOnly])
# def SingleAuthorView (request, slug):
#     author_queryset = Author.objects.filter(author=slug)
#     if not author_queryset:
#       return Response({"error": "Author do not exists."}, status=status.HTTP_404_NOT_FOUND)
#     author_data = AuthorSerializer(author_queryset)
#     return Response(author_data, status=status.HTTP_200_OK)
