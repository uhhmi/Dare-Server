""" Books Manage related url's views """
# pylint: disable=invalid-name, line-too-long

from django.urls import path

from . import views

app_name = "book_api"

# Book and genre's 

urlpatterns = [
    path("list/", views.ListView.as_view(), name="list"),

    path("author/<slug:slug>/", views.AuthorView.as_view(), name="author"),
    path("author-books/<slug:slug>/", views.AuthorBooksView.as_view(), name="items_by_author"),

    path("search/", views.SearchView.as_view(), name="items"), # expects a query_params passed through the url.
    # Waiting for a only book search.
    path("categories/", views.CategoriesView.as_view(), name="genres"),
    path("category/<slug:slug>/", views.CategoryView.as_view(), name="genre"),
    path("category-books/<slug:slug>/", views.CategoryBooksView.as_view(), name="items_by_category"),

    path("collect/", views.CollectionView.as_view(), name="collect"), # Adding to collection /POST/
    path("collect/<int:book_id>/delete/", 
         views.DeleteFromCollectionView.as_view(), name="delete_collected"), # Deletion from collection /POST/
    path("collection/", views.CollectedBooksView.as_view(), name="collection"), # List of collected books /GET/
    
    path("<slug:slug>/", views.BookView.as_view(), name="book"),
]
