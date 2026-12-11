from django.urls import path
from . import views

urlpatterns = [
    # Home and Store
    path('', views.home, name='home'),
    path('store/', views.store, name='store'),

    # User Account
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('account/', views.account, name='account'),

    # Addresses
    path('addresses/', views.addresses, name='addresses'),
    path('addresses/add/', views.add_address, name='add_address'),
    path(
        'addresses/<int:address_id>/edit/',
        views.edit_address,
        name='edit_address'
    ),
    path(
        'addresses/<int:address_id>/delete/',
        views.delete_address,
        name='delete_address'
    ),
    path(
        'addresses/<int:address_id>/default/',
        views.set_default_address,
        name='set_default_address'
    ),

    # Shopping Cart
    path(
        'add-to-cart/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),
    path('cart/', views.cart, name='cart'),

    path(
        'increase-cart/<int:product_id>/',
        views.increase_cart,
        name='increase_cart'
    ),
    path(
        'decrease-cart/<int:product_id>/',
        views.decrease_cart,
        name='decrease_cart'
    ),
    path(
        'remove-cart/<int:product_id>/',
        views.remove_cart,
        name='remove_cart'
    ),

    # Favorites
    path('favorites/', views.favorites, name='favorites'),
    path(
        'add-favorite/<int:product_id>/',
        views.add_favorite,
        name='add_favorite'
    ),
    path(
        'remove-favorite/<int:product_id>/',
        views.remove_favorite,
        name='remove_favorite'
    ),

    # Orders
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/', views.order_success, name='order_success'),
]
