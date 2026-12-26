from django.urls import path
from . import views

urlpatterns = [
    path("additem/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("", views.cart_detail, name="cart_detail"),
    path("remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
]