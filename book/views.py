# from rest_framework.decorators import api_view, permission_classes

from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, DestroyAPIView
from rest_framework.permissions import AllowAny
from users.authentications import CookieOAuth2Authentication, SoftCookieOAuth2Authentication
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .serializers import BookSerializer, GenreDetailSerializer, AuthorSerializer, CollectedBookSerializer
from .models import Book, Genre, Author, CollectedBook

class ListView (ListAPIView):
    """ Listing instances of the Pdf model"""
    permission_classes = [AllowAny]
    authentication_classes = [SoftCookieOAuth2Authentication]
    queryset = Book.objects.none()
    serializer_class = BookSerializer

    def get_queryset(self):
        genre_slug = self.kwargs.get("slug")
        genre = get_object_or_404(Genre, slug=genre_slug)
        return Book.objects.filter(main_genre=genre)[:18]

class BookView (RetrieveAPIView):
    """ Single Book endpoint """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    authentication_classes = [SoftCookieOAuth2Authentication]
    lookup_field = "slug"

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

class GenreView (RetrieveAPIView):
    """ Single Cateogry endpoint """
    queryset = Genre.objects.all()
    serializer_class = GenreDetailSerializer
    lookup_field = "slug"

class GenresListView (ListAPIView):
    """ Cats cutiie """
    queryset = Genre.objects.none()
    serializer_class= GenreDetailSerializer

    def get_queryset(self):
        queryset = Genre.objects.all()
        limit = self.kwargs.get("limit")

        if limit and limit > 0:
            queryset = queryset.order_by("?")[:limit]

        return queryset

class SearchListView(ListAPIView):
    """ View getter of instance for a search view """
    serializer_class = BookSerializer
    authentication_classes = [SoftCookieOAuth2Authentication]

    def get_queryset(self):
        queryset = Book.objects.all()
        title = self.request.query_params.get("title")
        genres = self.request.query_params.getlist("genre")

        if title:
            queryset = queryset.filter(title__icontains=title)

        elif genres:
            if len(genres) > 3:
                raise ValidationError("Maximum 3 genres allowed")

            query = Q()
            for genre in genres:
                query |= Q(genres__slug__iexact=genre)

            queryset = queryset.filter(query).distinct()

        else:
            author = self.request.query_params.get("author")
            if author:
                queryset = queryset.filter(author__author__exact=author)

        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

class CollectionView (CreateAPIView):
    """ Organize a collection of books based on what the user has saved. """
    queryset = CollectedBook.objects.all()
    authentication_classes = [CookieOAuth2Authentication]
    serializer_class = CollectedBookSerializer

    def post(self, request, *args, **kwargs):
        """..."""
        user = request.user

        if user:
            request.data["user_id"] = user.pk

        response = super().post(request, *args, **kwargs)

        if response.status_code == 400:
            return Response({"error": "A error has ocurred"}, status=status.HTTP_400_BAD_REQUEST)
        return response

class DeleteFromCollectionView (DestroyAPIView):
    """ This could be a ViewSet """
    queryset = CollectedBook.objects.all()
    serializer_class = CollectedBookSerializer
    authentication_classes = [CookieOAuth2Authentication]

    def get_object(self):
        """..."""

        user = self.request.user
        book_id = self.kwargs['book_id']

        if book_id and user.is_authenticated:
            return CollectedBook.objects.get(
                user_id=user,
                book_id=book_id
            )

class CollectedBooksView (ListAPIView):
    """..."""
    serializer_class = CollectedBookSerializer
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

class SingleAuthorView(RetrieveAPIView):
    """ Single Author endpoint"""
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    lookup_field = "slug"


# Example of FBV.

# @api_view(http_method_names=["GET",])
# @permission_classes([permissions.DjangoModelPermissionsOrAnonReadOnly])
# def SingleAuthorView (request, slug):
#     author_queryset = Author.objects.filter(author=slug)
#     if not author_queryset:
#       return Response({"error": "Author do not exists."}, status=status.HTTP_404_NOT_FOUND)
#     author_data = AuthorSerializer(author_queryset)
#     return Response(author_data, status=status.HTTP_200_OK)
