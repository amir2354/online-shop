from django.urls import path
from . import views

urlpatterns = [
    path("show/", views.showproduct, name="product_list"),
    path("<int:product_id>/", views.product_detail, name="product_detail"),
    path("category/", views.showcategory)
]