from django.db import models
from django.conf import settings
import secrets


def generate_tracking_code():
    return f"SP-{secrets.randbelow(90000000) + 10000000}"


class Category(models.Model):
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products'
    )

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    image_url = models.URLField(blank=True)
    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Address(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='addresses'
    )

    title = models.CharField(
        max_length=100,
        verbose_name='عنوان آدرس'
    )

    province = models.CharField(
        max_length=100,
        verbose_name='استان'
    )

    city = models.CharField(
        max_length=100,
        verbose_name='شهر'
    )

    district = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='محله'
    )

    street_address = models.TextField(
        verbose_name='خیابان و آدرس کامل'
    )

    plaque = models.CharField(
        max_length=30,
        blank=True,
        verbose_name='پلاک'
    )

    unit = models.CharField(
        max_length=30,
        blank=True,
        verbose_name='واحد'
    )

    postal_code = models.CharField(
        max_length=20,
        verbose_name='کد پستی'
    )

    is_default = models.BooleanField(
        default=False,
        verbose_name='آدرس پیش‌فرض'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_default', '-created_at']
        verbose_name = 'آدرس'
        verbose_name_plural = 'آدرس‌ها'

    def __str__(self):
        return f"{self.title} - {self.city}"


class Order(models.Model):

    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('processing', 'در حال آماده‌سازی'),
        ('shipped', 'ارسال شده'),
        ('delivered', 'تحویل داده شده'),
        ('cancelled', 'لغو شده'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )

    tracking_code = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        editable=False
    )

    customer_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)

    address_title = models.CharField(
        max_length=100,
        blank=True
    )

    province = models.CharField(
        max_length=100,
        blank=True
    )

    city = models.CharField(
        max_length=100,
        blank=True
    )

    district = models.CharField(
        max_length=150,
        blank=True
    )

    address = models.TextField()

    postal_code = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)

    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.tracking_code} - {self.customer_name}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    product_name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return self.product_name
