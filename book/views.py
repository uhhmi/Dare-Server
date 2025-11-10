# from rest_framework.decorators import api_view, permission_classes

from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, DestroyAPIView
from users.authentications import CookieOAuth2Authentication, SoftCookieOAuth2Authentication
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .serializers import (BookSerializer, GenreSimpleSerializer, GenreDetailSerializer, 
                          AuthorSimpleSerializer, AuthorSerializer, CollectedBookSerializer)
from .models import Book, Genre, Author, CollectedBook

class ListView (ListAPIView):
    """ Listing instances of the Pdf model"""
    authentication_classes = [SoftCookieOAuth2Authentication]
    queryset = Book.objects.none()
    serializer_class = BookSerializer

    def get_queryset(self):
        genre_slug = self.kwargs.get("slug")
        genre = get_object_or_404(Genre, slug=genre_slug)
        return Book.objects.filter(main_genre=genre)[:18]

class BookView (RetrieveAPIView):
    """ Single Book endpoint """
    authentication_classes = [SoftCookieOAuth2Authentication]
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    lookup_field = "slug"

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

class GenreView (RetrieveAPIView):
    """ Single Cateogry endpoint """
    queryset = Genre.objects.exclude(id=24)
    serializer_class = GenreDetailSerializer
    lookup_field = "slug"

class GenresListView (ListAPIView):
    """ Cats cutiie """
    queryset = Genre.objects.none()
    serializer_class= GenreDetailSerializer

    def get_queryset(self):
        queryset = Genre.objects.exclude(id=24)
        limit = self.kwargs.get("limit")

        if limit and limit > 0:
            queryset = queryset.order_by("?")[:limit]

        return queryset

class SearchListView(ListAPIView):
    """ 
        Global search view: books, authors, and genres 
        search variant display all togethers.
    """
    authentication_classes = [SoftCookieOAuth2Authentication]
    serializer_class = BookSerializer
    queryset = Book.objects.none()

    def list(self, *args, **kwargs): 
        search = self.request.query_params.get("search")
        genres = self.request.query_params.getlist("genre")
        author = self.request.query_params.get("author")

        simple = self.request.query_params.get("simple") in ["1", "true", "True"]

        ctx = self.get_serializer_context()

        results = {
            "books": [],
            "authors": [],
            "genres": []
        }

        # If request comes from any search bar
        if search:
            book_qs = Book.objects.filter(title__icontains=search)
            results["books"] = BookSerializer(book_qs, many=True, context=ctx).data

            if not simple:
                author_qs = Author.objects.filter(author__icontains=search)
                genre_qs = Genre.objects.filter(name__icontains=search)

                results["authors"] = AuthorSimpleSerializer(author_qs, many=True, context=ctx).data
                results["genres"] = GenreSimpleSerializer(genre_qs, many=True, context=ctx).data
            
            return Response(results)
        
        # If request comes from Collect option genres or Specific Genre page
        elif genres:
            if len(genres) > 3:
                raise ValidationError("Maximum 3 genres allowed")
            
            query = Q()
            for genre in genres:
                query |= Q(genres__slug__iexact=genre)

            book_qs = Book.objects.filter(query).distinct()
            results["books"] = BookSerializer(book_qs, many=True, context=self.get_serializer_context()).data
            
            return Response(results)
        
        # If request comes from Author page
        elif author:
            book_qs = Book.objects.filter(author__author__exact=author)
            results["books"] = BookSerializer(book_qs, many=True, context=self.get_serializer_context()).data

            return Response(results)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.user:
            context['user'] = self.request.user
        return context

class CollectionView (CreateAPIView):
    """ Organize a collection of books based on what the user has saved. """
    authentication_classes = [CookieOAuth2Authentication]
    queryset = CollectedBook.objects.all()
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
