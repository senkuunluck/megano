from rest_framework import serializers
from rest_framework.fields import SerializerMethodField

from .models import Profile, Product, Tag, Review, Specifications, Category, SaleProduct, BasketItem, Order, \
    OrderProduct


class ProfileSerializer(serializers.ModelSerializer):
    avatar = SerializerMethodField()
    class Meta:
        model = Profile
        fields = ["fullName", "email", "phone", "avatar"]

    def get_avatar(self, obj):
        if obj.avatar:
            return {"src": obj.avatar.url,
                    "alt": obj.avatar.name}
        return None


    def update(self, instance, validated_data):
        avatar_file = self.context["request"].FILES.get("avatar")
        if avatar_file:
            instance.avatar = avatar_file
            instance.save()
        return instance


class ProfileAvatarSerializer(serializers.ModelSerializer):
    avatar = SerializerMethodField()

    class Meta:
        model = Profile
        fields = ['avatar']


    def get_avatar(self, obj):
        if obj.avatar:
            return {"src": obj.avatar.url,
                    "alt": obj.avatar.name}
        return None


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class CategorySerializer(serializers.ModelSerializer):
    image = SerializerMethodField()
    subcategories = SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'title', 'image', 'subcategories']

    def get_image(self, obj):
        if obj.image:
            return {"src": obj.image.url,
                    "alt": obj.image.name}
        return None

    def get_subcategories(self, obj):
        request = self.context.get('request')
        data = obj.subcategories.all()
        serializer = CategorySerializer(data, many=True, context={'request': request})
        return serializer.data

class SpecificationsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specifications
        fields = ['id', 'name']


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['author', 'email', 'text', 'rate', 'date']


class ProductsSerializer(serializers.ModelSerializer):
    images = SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)
    reviews = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'category', 'price', 'count', 'date', 'title', 'description', 'fullDescription',
                  'freeDelivery', 'images', 'tags', 'reviews', 'rating']

    def get_images(self, obj):
        request = self.context.get('request')
        images = obj.images.all()
        return [{
            "src": request.build_absolute_uri(img.image.url) if request else img.image.url,
            "alt": f"Image of {obj.title}"
        } for img in images]

    def get_reviews(self, obj):
        return obj.reviews.count() if obj.reviews else 0

class ProductShortSerializer(serializers.ModelSerializer):
    # переопределяем count из Product.count → BasketItem.count
    count = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'price', 'count', 'date', 'title', 'description',
            'freeDelivery', 'images', 'tags', 'reviews', 'rating'
        ]

    def get_count(self, obj):
        """Возвращает количество в корзине, а не на складе"""
        basket_items = self.context.get('basket_items', {})
        return basket_items.get(obj.pk, 0)

    def get_images(self, obj):
        request = self.context.get('request')
        return [{
            "src": request.build_absolute_uri(img.image.url) if request else img.image.url,
            "alt": f"Image of {obj.title}"
        } for img in obj.images.all()]

    def get_reviews(self, obj):
        return obj.reviews.count()

    def get_tags(self, obj):
        return [{'id': t.id, 'name': t.name} for t in obj.tags.all()]


class ProductDetailSerializer(serializers.ModelSerializer):
    images = SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    specifications = SpecificationsSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'category', 'price', 'count', 'date', 'title', 'description',
                  'fullDescription', 'freeDelivery', 'images', 'tags', 'reviews', 'specifications', 'rating']

    def get_images(self, obj):
        request = self.context.get('request')
        images = obj.images.all()
        return [{
            "src": request.build_absolute_uri(img.image.url) if request else img.image.url,
            "alt": f"Image of {obj.title}"
        } for img in images]


class SalesProductSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    images = SerializerMethodField()
    price = SerializerMethodField()
    title = SerializerMethodField()
    salePrice = SerializerMethodField()
    dateFrom = SerializerMethodField()
    dateTo = SerializerMethodField()

    class Meta:
        model = SaleProduct
        fields = ['id', 'price', 'salePrice', 'dateFrom', 'dateTo', 'title', 'images']

    def get_id(self, obj):
        return obj.product.id

    def get_title(self, obj):
        return obj.product.title

    def get_salePrice(self, obj):
        return obj.sale_price

    def get_price(self, obj):
        return obj.product.price

    def get_dateFrom(self, obj):
        return obj.date_from.strftime("%d-%m")

    def get_dateTo(self, obj):
        return obj.date_to.strftime("%d-%m")

    def get_images(self, obj):
        request = self.context.get('request')
        images = obj.product.images.all()
        return [{
            "src": request.build_absolute_uri(img.image.url) if request else img.image.url,
            "alt": f"Image of {obj.product.title}"
        } for img in images]



class OrderProductSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='product.id')
    category = serializers.IntegerField(source='product.category.id')
    title = serializers.CharField(source='product.title')
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    count = serializers.IntegerField()
    date = serializers.DateField(source='product.date')
    description = serializers.CharField(source='product.description')
    freeDelivery = serializers.BooleanField(source='product.freeDelivery')
    images = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    rating = serializers.DecimalField(source='product.rating', max_digits=3, decimal_places=2)

    class Meta:
        model = OrderProduct
        fields = [
            'id', 'category', 'price', 'count', 'date',
            'title', 'description', 'freeDelivery',
            'images', 'tags', 'reviews', 'rating'
        ]

    def get_images(self, obj):
        request = self.context.get('request')
        return [{
            "src": request.build_absolute_uri(img.image.url) if request else img.image.url,
            "alt": f"Image of {obj.product.title}"
        } for img in obj.product.images.all()]

    def get_tags(self, obj):
        return [{'id': t.id, 'name': t.name} for t in obj.product.tags.all()]

    def get_reviews(self, obj):
        return obj.product.reviews.count()


class OrderSerializer(serializers.ModelSerializer):
    products = OrderProductSerializer(many=True)
    fullName = serializers.CharField(source='user.profile.fullName')
    email = serializers.EmailField(source='user.profile.email')
    phone = serializers.CharField(source='user.profile.phone')
    createdAt = serializers.SerializerMethodField()

    paymentType = serializers.CharField(read_only=True)
    deliveryType = serializers.CharField(read_only=True)
    totalCost = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'createdAt', 'fullName', 'email', 'phone',
                  'deliveryType', 'paymentType', 'totalCost', 'status', 'city', 'address', 'products']

    def get_createdAt(self, obj):
        return obj.created_at.strftime('%Y-%m-%d %H:%M')


class OrderConfirmSerializer(serializers.ModelSerializer):
    fullName = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    phone = serializers.CharField(write_only=True)

    class Meta:
        model = Order
        fields = [
            'fullName', 'email', 'phone',
            'delivery_type', 'payment_type',
            'city', 'address'
        ]

    def update(self, instance, validated_data):
        user = instance.user
        profile = user.profile
        profile.fullName = validated_data.pop('fullName', profile.fullName)
        profile.phone = validated_data.pop('phone', profile.phone)
        profile.email = validated_data.pop('email', profile.email)
        profile.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PaymentSerializer(serializers.Serializer):
    number = serializers.CharField(max_length=16)
    name = serializers.CharField(max_length=100)
    month = serializers.CharField(max_length=2)
    year = serializers.CharField(max_length=4)
    code = serializers.CharField(max_length=3)

    def validate_number(self, value):
        if not value.isdigit() or len(value) != 16:
            raise serializers.ValidationError("Invalid card number")
        return value

    def validate_code(self, value):
        if not value.isdigit() or len(value) != 3:
            raise serializers.ValidationError("Invalid CVV")
        return value