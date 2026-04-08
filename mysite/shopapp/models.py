from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.contrib.auth.models import User
from django.db.models import ForeignKey


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    fullName = models.CharField(max_length=100, null=False, blank=True)
    phone = models.CharField(max_length=11, null=True, unique=True, blank=True)
    email = models.EmailField(max_length=100, null=True, unique=True, blank=True)
    avatar = models.ImageField(null=True, upload_to='avatars')

    def __str__(self):
        return f"Profile(pk={self.pk}, fullName={self.fullName})"


class Product(models.Model):
    category = ForeignKey('Category', on_delete=models.SET_NULL, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[
        MinValueValidator(0, message='Цена товара не может быть отрицательной')
    ])
    count = models.IntegerField(default=0, validators=[
        MinValueValidator(0, message='Количество товара не может быть отрицательным')
    ])
    date = models.DateField(auto_now_add=True)
    title = models.CharField(max_length=100, null=False)
    description = models.TextField(max_length=300, null=False, blank=True)
    fullDescription = models.TextField(max_length=1000, null=False, blank=True)
    freeDelivery = models.BooleanField(default=True)
    tags = models.ManyToManyField('Tag')
    specifications = ForeignKey('Specifications', on_delete=models.SET_NULL, null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, validators=[
        MinValueValidator(0, message='Рейтинг не может быть меньше 0'),
        MaxValueValidator(5, message='Рейтинг не может быть больше 5')])


def product_images_directory_path(instance: "ProductImage", filename: str) -> str:
    return "products/product_{pk}/images/{filename}".format(
        pk=instance.product.pk,
        filename=filename,
    )

def category_images_directory_path(instance: "Category", filename: str) -> str:
    return "categories/category_{pk}/images/{filename}".format(
        pk=instance.pk,
        filename=filename,
    )

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(null=True, upload_to=product_images_directory_path)


class Category(models.Model):
    title = models.CharField(max_length=100, null=False)
    image = models.ImageField(null=True, upload_to=category_images_directory_path)
    parent = models.ForeignKey('self', null=True, blank=True,
                               on_delete=models.CASCADE, related_name='subcategories')
    tags = models.ManyToManyField('Tag', related_name='categories')

class Tag(models.Model):
    name = models.CharField(max_length=100, null=False)

class Specifications(models.Model):
    name = models.CharField(max_length=100, null=False)
    value = models.CharField(max_length=1000, null=False)


class Review(models.Model):
    class Meta:
        ordering = ['-date']

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    author = models.CharField(max_length=100, null=False)
    email = models.EmailField(max_length=100, null=False)
    text = models.TextField()
    rate = models.DecimalField(max_digits=3, decimal_places=2, validators=[
        MinValueValidator(0, message='Рейтинг не может быть меньше 0'),
        MaxValueValidator(5, message='Рейтинг не может быть меньше 5')])
    date = models.DateField(auto_now_add=True)


class SaleProduct(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales')
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)
    date_from = models.DateField()
    date_to = models.DateField()


class Basket(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)


class BasketItem(models.Model):
    basket = models.ForeignKey(Basket, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    count = models.PositiveIntegerField()


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    payment_type = models.CharField(
        max_length=20,
        choices=[('online', 'Онлайн'), ('cash', 'Наличные')],
        default='online'
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('accepted', 'Принят'),
            ('paid', 'Оплачен'),
            ('delivered', 'Доставлен')
        ],
        default='accepted'
    )

    city = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=200, blank=True)
    delivery_type = models.CharField(
        max_length=20,
        choices=[('free', 'Бесплатная'), ('paid', 'Платная')],
        default='free'
    )
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)


class OrderProduct(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='products')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)

    count = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)