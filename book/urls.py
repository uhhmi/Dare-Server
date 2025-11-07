""" Books Manage related url's views """
# pylint: disable=invalid-name, line-too-long

from django.urls import path

from . import views

app_name = "book_api"

urlpatterns = [
    path("list/<slug:slug>/", views.ListView.as_view(), name="list"),
    path("book/<slug:slug>/", views.BookView.as_view(), name="book"),
    path("author/<slug:slug>/", views.SingleAuthorView.as_view(), name="author"),
    path("items/", views.SearchListView.as_view(), name="search"), # expects a query_params passed through the url.
    path("genre/<slug:slug>", views.GenreView.as_view(), name="genre"),
    path("genres/<int:limit>/", views.GenresListView.as_view(), name="genres"),
    path("collect/", views.CollectionView.as_view(), name="collect"),
    path("collect/<int:book_id>/delete/", views.DeleteFromCollectionView.as_view(), name="delete_collected"),
    path("collection/", views.CollectedBooksView.as_view(), name="collection"),
]
