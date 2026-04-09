from django.urls import path, include
from rest_framework import routers

from .views import UserRegistrationView, UserLogOutView, UserLoginView, ProfileAvatarUpdate, ProfileView, \
    ProfilePasswordUpdate, ProductReviewView, TagListView, CategoryListView, ProductDetailView, ProductsHomeView, \
    ProductCatalogView, ProductsBannersView, SalesView, BasketView, OrdersView, OrderView, PaymentView

router = routers.DefaultRouter()
router.register('products', ProductsHomeView, basename='products-home')
router.register('catalog', ProductCatalogView, basename='catalog')

app_name = 'shopapp'


urlpatterns = [
    path('sign-up', UserRegistrationView.as_view(), name='sign-up'),
    path('sign-in', UserLoginView.as_view(), name='sign-in'),
    path('sign-out', UserLogOutView.as_view(), name='sign-out'),
    path('profile', ProfileView.as_view(), name='profile'),
    path('profile/password', ProfilePasswordUpdate.as_view(), name='password'),
    path('profile/avatar', ProfileAvatarUpdate.as_view(), name='avatar'),
    path('', include(router.urls)),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('product/<int:pk>/reviews', ProductReviewView.as_view(), name='product-review'),
    path('categories', CategoryListView.as_view(), name='categories'),
    path('banners/', ProductsBannersView.as_view(), name='banners'),
    path('tags', TagListView.as_view(), name='tags'),
    path('sales', SalesView.as_view(), name='sales'),
    path('basket', BasketView.as_view(), name='basket'),
    path('orders', OrdersView.as_view(), name='orders'),
    path('order/<int:pk>', OrderView.as_view(), name='order-detail'),
    path('payment/<int:pk>', PaymentView.as_view(), name='payment'),
]