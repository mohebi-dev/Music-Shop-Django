from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
import random
import string


class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="نام محصول")
    category = models.CharField(max_length=100, verbose_name="دسته‌بندی")
    category_new = models.ForeignKey(
        'Category',
        on_delete=models.SET_NULL,
        related_name='products',
        verbose_name="دسته‌بندی جدید",
        null=True,
        blank=True
    )
    description = models.TextField(verbose_name="توضیحات")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت")
    image = models.ImageField(upload_to='products/', verbose_name="تصویر")
    slug = models.SlugField(unique=True, blank=True, verbose_name="اسلاگ")
    is_new = models.BooleanField(default=False, verbose_name="محصول جدید")
    is_bestseller = models.BooleanField(default=False, verbose_name="پرفروش")
    discount_percent = models.IntegerField(default=0, verbose_name="درصد تخفیف")
    stock = models.IntegerField(default=10, validators=[MinValueValidator(0)], verbose_name="موجودی")
    is_active = models.BooleanField(default=True, verbose_name="فعال")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def discounted_price(self):
        if self.discount_percent > 0:
            return self.price * (100 - self.discount_percent) / 100
        return self.price

    @property
    def is_available(self):
        return self.stock > 0 and self.is_active

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name="محصول")
    image = models.ImageField(upload_to='product_gallery/', verbose_name="تصویر")
    alt_text = models.CharField(max_length=200, blank=True, verbose_name="متن جایگزین")
    order = models.IntegerField(default=0, verbose_name="ترتیب")

    class Meta:
        ordering = ['order']
        verbose_name = "تصویر محصول"
        verbose_name_plural = "تصاویر محصولات"

    def __str__(self):
        return f"تصویر برای {self.product.name}"


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name="محصول")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر")
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name="امتیاز")  # 1-5
    comment = models.TextField(verbose_name="نظر")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    is_verified = models.BooleanField(default=False, verbose_name="تأیید شده")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "نظر"
        verbose_name_plural = "نظرات"

    def __str__(self):
        return f"نظر {self.user.username} برای {self.product.name}"


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول")
    added_date = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ افزودن")

    class Meta:
        unique_together = ['user', 'product']
        ordering = ['-added_date']
        verbose_name = "علاقه‌مندی"
        verbose_name_plural = "علاقه‌مندی‌ها"

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


# ==================== مدل‌های سبد خرید و سفارش ====================

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="کاربر")
    session_key = models.CharField(max_length=40, null=True, blank=True, verbose_name="کلید سشن")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "سبد خرید"
        verbose_name_plural = "سبدهای خرید"

    def __str__(self):
        if self.user:
            return f"سبد خرید {self.user.username}"
        return f"سبد خرید (سشن: {self.session_key})"

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        return sum(item.total_price for item in self.items.all())

    @property
    def total_discount(self):
        return sum(item.total_discount for item in self.items.all())

    @property
    def final_total(self):
        return self.subtotal - self.total_discount


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name="سبد خرید")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول")
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)], verbose_name="تعداد")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ افزودن")

    class Meta:
        unique_together = ['cart', 'product']
        ordering = ['-added_at']
        verbose_name = "آیتم سبد خرید"
        verbose_name_plural = "آیتم‌های سبد خرید"

    def __str__(self):
        return f"{self.quantity} عدد {self.product.name}"

    @property
    def unit_price(self):
        return self.product.discounted_price

    @property
    def total_price(self):
        return self.unit_price * self.quantity

    @property
    def total_discount(self):
        if self.product.discount_percent > 0:
            original_total = self.product.price * self.quantity
            return original_total - self.total_price
        return 0

    @property
    def is_available(self):
        return self.product.is_available and self.quantity <= self.product.stock


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', '📝 در انتظار پرداخت'),
        ('paid', '✅ پرداخت شده'),
        ('processing', '🔄 در حال پردازش'),
        ('shipped', '🚚 ارسال شده'),
        ('delivered', '📦 تحویل داده شده'),
        ('cancelled', '❌ لغو شده'),
    ]

    PAYMENT_METHODS = [
        ('online', '💳 پرداخت آنلاین'),
        ('cash', '💵 پرداخت در محل'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name="کاربر")
    order_number = models.CharField(max_length=20, unique=True, verbose_name="شماره سفارش")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="وضعیت")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='online',
                                      verbose_name="روش پرداخت")


    full_name = models.CharField(max_length=255, verbose_name="نام کامل")
    email = models.EmailField(verbose_name="ایمیل")
    phone = models.CharField(max_length=15, verbose_name="تلفن")
    address = models.TextField(verbose_name="آدرس")

    province = models.CharField(max_length=100, verbose_name="استان", blank=True, null=True)
    city = models.CharField(max_length=100, verbose_name="شهر", blank=True, null=True)
    postal_code = models.CharField(max_length=10, verbose_name="کد پستی", blank=True, null=True)
    order_notes = models.TextField(verbose_name="یادداشت سفارش", blank=True, null=True)

    subtotal = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="جمع کل")
    discount_total = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="تخفیف کل")
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="هزینه ارسال")
    tax_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="مالیات")
    final_total = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="مبلغ نهایی")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ به‌روزرسانی")
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name="تاریخ پرداخت")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

    def __str__(self):
        return f"سفارش #{self.order_number} - {self.user.username}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = 'ORD' + ''.join(random.choices(string.digits, k=7))
        super().save(*args, **kwargs)

    @property
    def status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="سفارش")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="محصول")
    quantity = models.PositiveIntegerField(verbose_name="تعداد")
    unit_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت واحد")
    discount_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="مقدار تخفیف")

    class Meta:
        ordering = ['id']
        verbose_name = "آیتم سفارش"
        verbose_name_plural = "آیتم‌های سفارش"

    def __str__(self):
        return f"{self.quantity} عدد {self.product.name}"

    @property
    def total_price(self):
        return self.unit_price * self.quantity

    @property
    def final_price(self):
        return self.total_price - self.discount_amount


class Article(models.Model):
    CATEGORY_CHOICES = [
        ('educational', 'آموزشی'),
        ('news', 'اخبار'),
        ('reviews', 'بررسی محصولات'),
        ('tutorials', 'آموزش‌های عملی'),
        ('maintenance', 'نگهداری سازها'),
    ]

    title = models.CharField(max_length=200, verbose_name="عنوان مقاله")
    slug = models.SlugField(unique=True, blank=True, verbose_name="اسلاگ")
    content = models.TextField(verbose_name="محتوا")
    summary = models.TextField(verbose_name="خلاصه مقاله", max_length=300)
    image = models.ImageField(upload_to='articles/', verbose_name="تصویر کاور")
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="نویسنده")
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, verbose_name="دسته‌بندی")
    published_date = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ انتشار")
    updated_date = models.DateTimeField(auto_now=True, verbose_name="تاریخ بروزرسانی")
    is_published = models.BooleanField(default=True, verbose_name="منتشر شده")
    view_count = models.IntegerField(default=0, verbose_name="تعداد بازدید")

    class Meta:
        ordering = ['-published_date']
        verbose_name = "مقاله"
        verbose_name_plural = "مقالات"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('article_detail', kwargs={'slug': self.slug})


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    slug = models.SlugField(unique=True, verbose_name="اسلاگ")
    image = models.ImageField(upload_to='categories/', verbose_name="تصویر")
    description = models.TextField(blank=True, verbose_name="توضیحات")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    order = models.IntegerField(default=0, verbose_name="ترتیب نمایش")

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)
