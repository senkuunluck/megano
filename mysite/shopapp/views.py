from itertools import product

from django.db.models import Avg
from rest_framework.decorators import action
from rest_framework import viewsets
from rest_framework.generics import get_object_or_404
from rest_framework.mixins import ListModelMixin
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from .serializers import ProfileAvatarSerializer, ProfileSerializer, ProductsSerializer, ProductDetailSerializer, \
    TagSerializer, CategorySerializer, SalesProductSerializer, BasketItemSerializer, ProductShortSerializer, \
    OrderSerializer, OrderConfirmSerializer, PaymentSerializer
from .models import Profile, Product, Review, Tag, Category, SaleProduct, Basket, BasketItem, Order, OrderProduct
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import login, logout, authenticate
from .pagination import CatalogPagination
import json
from django.db.models import Count

class UserRegistrationView(APIView):
    def post(self, request):
        json_key = next(iter(request.data.keys()))
        data = json.loads(json_key)
        username = data.get('username')
        password = data.get('password')
        name = data.get('name')

        if not username or not password or not name:
            return Response({'error': 'username, password, name is required'}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({'error': 'username is taken'}, status=400)

        user = User.objects.create_user(username=username, password=password, first_name=name)
        Profile.objects.create(user=user, fullName=name)
        login(request=self.request, user=user)
        return Response({'success': 'user created'}, status=201)


class UserLoginView(APIView):
    def post(self, request):
        json_key = next(iter(request.data.keys()))
        data = json.loads(json_key)
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return Response({'error': 'username, password is required'}, status=400)

        if not User.objects.filter(username=username).exists():
            return Response({'error': 'no such user'}, status=400)

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request=self.request, user=user)
            return Response({'success': 'user logged in'}, status=200)
        return Response({'error': 'invalid credentials'}, status=400)


class UserLogOutView(APIView):
    def post(self, request):
        logout(request)
        return Response({'success': 'user logged out'}, status=200)


class ProfileView(APIView):
    def get(self,request):
        profile = Profile.objects.get(user=request.user)
        serializer = ProfileSerializer(profile, many=False)
        return Response(serializer.data)

    def post(self,request):
        profile = Profile.objects.get(user=request.user)
        serializer = ProfileSerializer(profile, many=False)
        profile.fullName = request.data.get('fullName')
        profile.phone = request.data.get('phone')
        profile.email = request.data.get('email')
        profile.save()
        return Response(serializer.data)


class ProfilePasswordUpdate(APIView):
    def post(self,request):
        user = request.user
        current_password = request.data.get('currentPassword')
        new_password = request.data.get('newPassword')

        if not user.check_password(current_password):
            return Response({'error': 'invalid password'}, status=400)

        user.set_password(new_password)
        user.save()
        login(request=self.request, user=user)
        return Response({'success': 'user password updated'}, status=200)


class ProfileAvatarUpdate(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile = Profile.objects.get(user=request.user)
        avatar_file = request.FILES.get("avatar")
        if not avatar_file:
            return Response({"avatar": ["No file provided"]}, status=400)

        profile.avatar = avatar_file
        profile.save()

        serializer = ProfileAvatarSerializer(profile)
        return Response(serializer.data, status=200)


class ProductCatalogView(viewsets.ModelViewSet):
    queryset = Product.objects.prefetch_related('images', 'tags', 'reviews').all()
    serializer_class = ProductsSerializer
    pagination_class = CatalogPagination

    def get_queryset(self):
        queryset = (Product.objects
                    .filter(price__gte=self.request.query_params.get('filter[minPrice]', 0),
                            price__lte=self.request.query_params.get('filter[maxPrice]', 50000)
                    )
                    .prefetch_related('images', 'tags', 'reviews')
                    .all()
        )
        if self.request.query_params.get('filter[name]'):
            queryset = queryset.filter(title__icontains=self.request.query_params.get('filter[name]'))

        def str_to_bool(value):
            return str(value).lower() in ['true', '1', 'yes']

        free_delivery = self.request.query_params.get('filter[freeDelivery]')
        if free_delivery is not None:
            queryset = queryset.filter(freeDelivery=str_to_bool(free_delivery))

        available = self.request.query_params.get('filter[available]')
        if available is not None:
            if str_to_bool(available):
                queryset = queryset.filter(count__gt=0)

        if self.request.query_params.get('sort'):
            sort = self.request.query_params.get('sort')
            sort_type = self.request.query_params.get('sortType', 'dec')
            if sort:
                if sort == 'reviews':
                    queryset = queryset.annotate(reviews_count=Count('reviews'))
                    sort_field = 'reviews_count'
                else:
                    sort_field = sort
                direction = '-' if sort_type == 'dec' else ''
                queryset = queryset.order_by(direction + sort_field)

        if self.request.query_params.get('category'):
            print(self.request.query_params.get('category'))
            queryset = queryset.filter(category=self.request.query_params.get('category'))


        raw_tags = self.request.query_params.getlist('tags[]')
        tag_ids = [int(x) for x in raw_tags if str(x).isdigit()]

        for tag_id in tag_ids:
            queryset = queryset.filter(tags__id=tag_id)

        if tag_ids:
            queryset = queryset.distinct()

        # print(self.request.query_params)
        return queryset


class ProductsHomeView(viewsets.ModelViewSet):
    queryset = Product.objects.prefetch_related('category', 'images', 'tags', 'reviews').all()
    serializer_class = ProductsSerializer

    @action(detail=False, methods=['get'], url_path='popular')
    def popular(self, request):
        popular_products = (Product.objects.
                            annotate(purchase_count=Count('orderproduct')).
                            order_by('-pk', '-purchase_count')[:8])
        serializer = self.get_serializer(popular_products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='limited')
    def limited(self, request):
        limited_products = self.queryset.filter(category__title='Лимитированные товары')[:16]
        serializer = self.get_serializer(limited_products, many=True)
        return Response(serializer.data)


class ProductsBannersView(APIView):
    def get(self, request):
        products = (Product.objects
            .prefetch_related('category', 'images', 'tags', 'reviews')
            .order_by('-date')[:3])
        serializer = ProductsSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)


class ProductDetailView(APIView):
    def get(self, request, pk):
        product = Product.objects.get(id=pk)
        serializer = ProductDetailSerializer(product, many=False, context={'request': request})
        return Response(serializer.data)


class ProductReviewView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        author = request.data.get('author')
        email = request.data.get('email')
        text = request.data.get('text')
        rate = request.data.get('rate')
        if not author or not email or not text or not rate:
            return Response({'error': 'author, email, text or rate is required'}, status=400)

        if request.user.is_authenticated:
            product = Product.objects.get(id=pk)
            review = Review.objects.create(author=author,
                                           email=email,
                                           text=text,
                                           rate=rate,
                                           product=product)
            review.save()
            new_rating = product.reviews.aggregate(Avg('rate'))
            product.rating = round(new_rating['rate__avg'], 1)
            product.save()
            return Response({'success': 'review created'}, status=200)
        else:
            return Response({
                'error': 'Авторизуйтесь для оставления отзыва',
                'login_url': '/api/sign-in/'
            }, status=401)

class CategoryListView(APIView):
    def get(self, request):
        categories = Category.objects.prefetch_related('subcategories').all()
        serializer = CategorySerializer(categories, many=True, context={'request': request})
        return Response(serializer.data)


class TagListView(APIView):

    def get(self, request):
        category_id = request.query_params.get('categoryId')
        if category_id:
            queryset = Tag.objects.filter(categories__id=category_id).all()
        else:
            queryset = Tag.objects.all()
        serializer = TagSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


class SalesView(APIView):
    def get(self, request):
        paginator = CatalogPagination()
        paginator.page_query_param = 'currentPage'
        queryset = SaleProduct.objects.all()

        page = paginator.paginate_queryset(queryset, request)
        serializer = SalesProductSerializer(page, many=True, context={'request': request})
        print(serializer.data)
        return paginator.get_paginated_response(serializer.data)


class BasketView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        basket, _ = Basket.objects.get_or_create(user=request.user)

        basket_items_dict = {item.product.pk: item.count for item in basket.items.all()}

        products = Product.objects.filter(
            basketitem__basket=basket
        ).prefetch_related('category', 'images', 'tags', 'reviews')

        serializer = ProductShortSerializer(
            products,
            many=True,
            context={
                'request': request,
                'basket_items': basket_items_dict
            }
        )
        return Response(serializer.data)

    def post(self, request):
        product_id = request.data.get('id')
        count = int(request.data.get('count', 1))

        product = Product.objects.get(pk=product_id)
        basket, _ = Basket.objects.get_or_create(user=request.user)

        basket_item, created = BasketItem.objects.get_or_create(
            product=product,
            basket=basket,
            defaults={'count': count}
        )

        if not created:
            basket_item.count += count
            basket_item.save()

        print(request)
        return self.get(request)

    def delete(self, request):
        product_id = request.data.get('id')
        count = int(request.data.get('count', 1))

        basket_item = get_object_or_404(
            BasketItem,
            basket__user=request.user,
            product__pk=product_id
        )

        basket_item.count = max(0, basket_item.count - count)
        if basket_item.count == 0:
            basket_item.delete()
        else:
            basket_item.save()

        print(request)
        return self.get(request)



class OrdersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = (
            Order.objects
            .filter(user=request.user)
            .select_related('user__profile')
            .prefetch_related(
                'products__product__images',
                'products__product__tags',
                'products__product__reviews',
                'products__product__category'
            )
            .order_by('-created_at')
        )

        serializer = OrderSerializer(
            orders,
            many=True,
            context={'request': request}
        )
        print(serializer.data)
        return Response(serializer.data)

    def post(self, request):
        user = request.user

        basket = Basket.objects.filter(user=user).first()
        if not basket or not basket.items.exists():
            return Response({'error': 'Basket is empty'}, status=400)

        order = Order.objects.create(user=user)

        total_cost = 0

        for item in basket.items.select_related('product'):
            product = item.product

            OrderProduct.objects.create(
                order=order,
                product=product,
                count=item.count,
                price=product.price
            )

            total_cost += product.price * item.count

        order.total_cost = total_cost
        order.save()

        basket.items.all().delete()

        return Response({'orderId': order.id}, status=200)

class OrderView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        order = get_object_or_404(
            Order.objects
            .select_related('user__profile')
            .prefetch_related(
                'products__product__images',
                'products__product__tags',
                'products__product__reviews',
                'products__product__category'
            ),
            pk=pk,
            user=request.user
        )

        serializer = OrderSerializer(order, context={'request': request})
        return Response(serializer.data)

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)

        serializer = OrderConfirmSerializer(
            order,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response({'success': 'order confirmed'}, status=200)

        return Response(serializer.errors, status=400)



class PaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)

        serializer = PaymentSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        if order.status == 'paid':
            return Response({'error': 'Order already paid'}, status=400)

        card_number = serializer.validated_data['number']

        if card_number.endswith('0'):
            return Response({'error': 'Payment failed'}, status=400)

        order.status = 'paid'
        order.save()
        return Response({
            'success': 'Payment successful',
            'orderId': pk
        }, status=200)