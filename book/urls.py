""" Books Manage related url's views """
# pylint: disable=invalid-name, line-too-long

from django.urls import path

from . import views

app_name = "book_api"

# Book and genre's 

urlpatterns = [
    path("list/", views.ListView.as_view(), name="list"),
    path("author/<slug:slug>/", views.SingleAuthorView.as_view(), name="author"),
    path("items/", views.SearchListView.as_view(), name="search"), # expects a query_params passed through the url.
    path("genre/<slug:slug>/", views.GenreView.as_view(), name="genre"),
    path("genres/<int:limit>/", views.GenresListView.as_view(), name="genres"),
    path("collect/", views.CollectionView.as_view(), name="collect"), # Adding to collection /POST/
    path("collect/<int:book_id>/delete/", 
         views.DeleteFromCollectionView.as_view(), name="delete_collected"), # Deletion from collection /POST/
    path("collection/", views.CollectedBooksView.as_view(), name="collection"), # List of collected books /GET/
    path("<slug:slug>/", views.BookView.as_view(), name="book"),
]
