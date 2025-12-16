from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from .models import Product, Review, Wishlist, Cart, CartItem, Order, OrderItem, Article
from .forms import ReviewForm, CustomUserCreationForm
from django.contrib.auth import login, logout
from .payments import ZarinPalPayment
from django.core.paginator import Paginator


# ==================== توابع کمکی سبد خرید ====================
def get_or_create_cart(request):
    """دریافت یا ایجاد سبد خرید برای کاربر - نسخه اصلاح شده"""
    if request.user.is_authenticated:

        try:
            cart, created = Cart.objects.get_or_create(user=request.user)
            print(f"✅ کاربر لاگین کرده - Cart ID: {cart.id}, Created: {created}, User: {request.user.username}")

            cart_items = cart.items.all()
            print(f"🛒 آیتم‌های سبد خرید: {cart_items.count()}")
            for item in cart_items:
                print(f"   - {item.product.name} : {item.quantity} عدد")

        except Exception as e:
            print(f"❌ خطا در ایجاد سبد خرید برای کاربر لاگین کرده: {e}")
            # ایجاد سبد خرید جدید در صورت خطا
            cart = Cart.objects.create(user=request.user)
            created = True

        return cart
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
            print(f"Session created: {session_key}")

        try:
            cart, created = Cart.objects.get_or_create(
                session_key=session_key,
                defaults={'user': None}
            )
            print(f"کاربر مهمان - Cart: {cart}, Created: {created}, Session: {session_key}")
        except Exception as e:
            print(f"Error creating cart: {e}")
            cart = Cart.objects.filter(session_key=session_key).first()
            if not cart:
                cart = Cart.objects.create(session_key=session_key, user=None)
            created = False

    return cart


def get_cart_items_count(request):
    try:
        cart = get_or_create_cart(request)
        count = cart.total_items
        print(f"Cart items count: {count}")
        return count
    except Exception as e:
        print(f"Error getting cart count: {e}")
        return 0


# ==================== ویوهای سبد خرید ====================

def cart_view(request):
    """صفحه سبد خرید"""
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('product').all()

    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'shop/cart.html', context)


def add_to_cart(request, product_id):
    """افزودن محصول به سبد خرید"""
    product = get_object_or_404(Product, id=product_id)

    if not product.is_available:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'error',
                'message': 'این محصول در حال حاضر موجود نیست'
            })
        messages.error(request, 'این محصول در حال حاضر موجود نیست')
        return redirect(request.META.get('HTTP_REFERER', 'index'))

    cart = get_or_create_cart(request)

    quantity = int(request.POST.get('quantity', 1))

    if quantity < 1:
        quantity = 1
    if quantity > product.stock:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'error',
                'message': f'تعداد درخواستی بیشتر از موجودی است. موجودی: {product.stock}'
            })
        messages.error(request, f'تعداد درخواستی بیشتر از موجودی است. موجودی: {product.stock}')
        return redirect(request.META.get('HTTP_REFERER', 'index'))

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )

    if not created:
        new_quantity = cart_item.quantity + quantity
        if new_quantity <= product.stock:
            cart_item.quantity = new_quantity
            cart_item.save()
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'error',
                    'message': f'تعداد درخواستی بیشتر از موجودی است. موجودی: {product.stock}'
                })
            messages.error(request, f'تعداد درخواستی بیشتر از موجودی است. موجودی: {product.stock}')
            return redirect(request.META.get('HTTP_REFERER', 'index'))

    request.session['cart_items_count'] = get_cart_items_count(request)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'{quantity} عدد "{product.name}" به سبد خرید اضافه شد',
            'cart_items_count': get_cart_items_count(request),
            'product_name': product.name,
            'quantity': quantity
        })

    messages.success(request, f'{quantity} عدد "{product.name}" به سبد خرید اضافه شد')
    return redirect(request.META.get('HTTP_REFERER', 'index'))


def update_cart_item(request, item_id):
    """به‌روزرسانی تعداد محصول در سبد خرید"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart = get_or_create_cart(request)

    if cart_item.cart != cart:
        return JsonResponse({'status': 'error', 'message': 'دسترسی غیرمجاز'})

    response_data = {}

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'increase':
            if cart_item.quantity < cart_item.product.stock:
                cart_item.quantity += 1
                cart_item.save()
                response_data['new_quantity'] = cart_item.quantity
            else:
                return JsonResponse({
                    'status': 'error',
                    'message': 'تعداد درخواستی بیشتر از موجودی است'
                })
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                response_data['new_quantity'] = cart_item.quantity
            else:
                cart_item.delete()
                response_data['item_total'] = 0
        elif action == 'remove':
            cart_item.delete()
            response_data['item_total'] = 0

    cart = get_or_create_cart(request)
    cart_items_count = get_cart_items_count(request)

    response_data.update({
        'status': 'success',
        'cart_items_count': cart_items_count,
        'subtotal': float(cart.subtotal),
        'total_discount': float(cart.total_discount),
        'final_total': float(cart.final_total),
        'item_total': float(cart_item.total_price) if hasattr(cart_item, 'pk') and cart_item.pk else 0,
        'item_id': item_id,
        'action': action
    })

    return JsonResponse(response_data)


def get_cart_summary(request):
    """دریافت خلاصه سبد خرید (برای نمایش در هدر)"""
    cart = get_or_create_cart(request)

    return JsonResponse({
        'items_count': get_cart_items_count(request),
        'subtotal': float(cart.subtotal),
        'final_total': float(cart.final_total)
    })


# ==================== ویوهای سفارش ====================

@login_required
def checkout(request):
    """صفحه تسویه حساب - نسخه اصلاح شده"""
    try:
        print("=== CHECKOUT DEBUG ===")
        print(f"User: {request.user}")
        print(f"Authenticated: {request.user.is_authenticated}")

        cart = get_or_create_cart(request)
        print(f"Cart ID: {cart.id}")
        print(f"Cart User: {cart.user}")
        print(f"Cart Session: {cart.session_key}")

        cart_items = cart.items.select_related('product').all()
        print(f"Cart items count: {cart_items.count()}")

        for i, item in enumerate(cart_items):
            print(f"Item {i + 1}: {item.product.name} - Qty: {item.quantity} - Available: {item.is_available}")

        if cart_items.count() == 0:
            print("❌ سبد خرید خالی است")
            messages.error(request, 'سبد خرید شما خالی است')
            return redirect('cart')

        unavailable_items = []
        for item in cart_items:
            if not item.is_available:
                unavailable_items.append(item.product.name)
                print(f"❌ محصول ناموجود: {item.product.name}")

        if unavailable_items:
            error_msg = f'محصولات زیر به تعداد درخواستی موجود نیستند: {", ".join(unavailable_items)}'
            print(f"❌ {error_msg}")
            messages.error(request, error_msg)
            return redirect('cart')

        print("✅ همه چیز اوکی، نمایش صفحه checkout")
        context = {
            'cart': cart,
            'cart_items': cart_items,
        }
        return render(request, 'shop/checkout.html', context)

    except Exception as e:
        print(f"❌ خطا در checkout: {e}")
        messages.error(request, 'خطا در بارگذاری صفحه تسویه حساب')
        return redirect('cart')


@login_required
def order_detail(request, order_id):
    """جزئیات سفارش"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})


@login_required
def order_history(request):
    """تاریخچه سفارش‌ها"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/order_history.html', {'orders': orders})


# ==================== ویوهای موجود ====================

def index(request):
    """صفحه اصلی با محصولات مختلف"""
    newest_products = Product.objects.filter(is_new=True)[:8]
    bestseller_products = Product.objects.filter(is_bestseller=True)[:8]
    discount_products = Product.objects.filter(discount_percent__gt=0)[:8]
    all_products = Product.objects.all()

    articles = Article.objects.filter(is_published=True).order_by('-published_date')[:5]

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    cart_items_count = get_cart_items_count(request)

    context = {
        'products': all_products,
        'newest_products': newest_products,
        'bestseller_products': bestseller_products,
        'discount_products': discount_products,
        'wishlist_status': wishlist_status,
        'cart_items_count': cart_items_count,
        'articles': articles,
    }
    return render(request, 'index.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    reviews = Review.objects.filter(product=product).order_by('-created_at')

    is_in_wishlist = False
    if request.user.is_authenticated:
        is_in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if request.method == 'POST':
        if not request.user.is_authenticated:
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': 'لطفاً ابتدا وارد شوید'})
            messages.error(request, "برای ثبت نظر باید وارد حساب کاربری خود شوید.")
            return redirect('login')

        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()

            if is_ajax:
                return JsonResponse({'status': 'success', 'message': 'نظر شما با موفقیت ثبت شد'})
            else:
                messages.success(request, "نظر شما با موفقیت ثبت شد!")
                return redirect(f'{request.path}?tab=reviews')
        else:
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': 'خطا در ثبت نظر'})
            else:
                messages.error(request, "خطا در ثبت نظر. لطفاً مجدد تلاش کنید.")
                return redirect(f'{request.path}?tab=reviews')
    else:
        form = ReviewForm()

    active_tab = request.GET.get('tab', 'description')

    cart_items_count = get_cart_items_count(request)

    context = {
        'product': product,
        'reviews': reviews,
        'form': form,
        'reviews_count': reviews.count(),
        'active_tab': active_tab,
        'is_in_wishlist': is_in_wishlist,
        'cart_items_count': cart_items_count,
    }
    return render(request, 'shop/product_detail.html', context)


@login_required
def delete_review(request, review_id):
    """حذف نظر کاربر"""
    if request.method == 'POST':
        try:
            review = get_object_or_404(Review, id=review_id)

            if review.user == request.user:
                review.delete()
                return JsonResponse({
                    'status': 'success',
                    'message': 'نظر شما حذف شد'
                })
            else:
                return JsonResponse({
                    'status': 'error',
                    'message': 'دسترسی غیر مجاز'
                }, status=403)

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            }, status=500)

    return JsonResponse({'status': 'error'}, status=400)


def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"خوش آمدی {user.username}! ثبت‌نام با موفقیت انجام شد.")
            return redirect('index')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def dashboard(request):
    """صفحه داشبورد کاربر"""
    return render(request, 'shop/dashboard.html', {
        'user': request.user
    })


def custom_logout(request):
    """خروج سفارشی"""
    logout(request)
    return redirect('index')


def search_products(request):
    """جستجوی محصولات"""
    query = request.GET.get('q', '')

    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(category__icontains=query)
        )
    else:
        products = Product.objects.all()[:12]

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    context = {
        'products': products,
        'query': query,
        'results_count': products.count(),
        'wishlist_status': wishlist_status,
    }
    return render(request, 'shop/search_results.html', context)


@login_required
def simple_toggle_wishlist(request, product_id):
    """روش AJAX - برگشت JSON"""
    product = get_object_or_404(Product, id=product_id)

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    item_exists = Wishlist.objects.filter(user=request.user, product=product).exists()

    if item_exists:
        Wishlist.objects.filter(user=request.user, product=product).delete()
        action = 'removed'
        message = "از علاقه‌مندی‌ها حذف شد"
    else:
        Wishlist.objects.create(user=request.user, product=product)
        action = 'added'
        message = "به علاقه‌مندی‌ها اضافه شد"

    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'action': action,
            'message': message,
            'wishlist_count': wishlist_count
        })

    messages.success(request, message)
    return redirect(request.META.get('HTTP_REFERER', 'index'))


@login_required
def wishlist_page(request):
    """صفحه علاقه‌مندی‌ها"""
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'shop/wishlist.html', {'wishlist_items': items})


@login_required
def payment_page(request, order_id):
    """صفحه پرداخت"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/payment.html', {'order': order})


@login_required
def process_payment(request, order_id):
    """پردازش پرداخت (شبیه‌سازی)"""
    order = get_object_or_404(Order, id=order_id, user=request.user)

    order.status = 'paid'
    order.paid_at = timezone.now()
    order.save()

    for item in order.items.all():
        item.product.stock -= item.quantity
        item.product.save()

    messages.success(request, f'پرداخت سفارش #{order.order_number} با موفقیت انجام شد')
    return redirect('order_detail', order_id=order.id)


@login_required
def create_payment_request(request, order_id):
    """ایجاد درخواست پرداخت - نسخه تستی"""
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status == 'paid':
        messages.info(request, 'این سفارش قبلاً پرداخت شده است')
        return redirect('order_detail', order_id=order.id)

    try:
        print("🔄 استفاده از درگاه تستی داخلی...")

        request.session['payment_authority'] = 'test_authority_12345'
        request.session['payment_order_id'] = order.id

        print(f"✅ درگاه تستی فعال، هدایت به صفحه پرداخت برای سفارش: {order.id}")

        return redirect('payment_page', order_id=order.id)

    except Exception as e:
        error_msg = f'خطا در ایجاد درخواست پرداخت: {str(e)}'
        print(f"❌ Exception: {error_msg}")
        messages.error(request, error_msg)
        return redirect('order_detail', order_id=order.id)


@login_required
def payment_verify(request):
    """بررسی وضعیت پرداخت بعد از بازگشت از درگاه"""
    authority = request.GET.get('Authority')
    status = request.GET.get('Status')

    saved_authority = request.session.get('payment_authority')
    order_id = request.session.get('payment_order_id')

    if not all([authority, status, saved_authority, order_id]):
        messages.error(request, 'اطلاعات پرداخت نامعتبر است')
        return redirect('cart')

    if authority != saved_authority:
        messages.error(request, 'اطلاعات پرداخت مطابقت ندارد')
        return redirect('cart')

    order = get_object_or_404(Order, id=order_id, user=request.user)
    zarinpal = ZarinPalPayment()

    if status == 'OK':
        amount = int(order.final_total)
        result = zarinpal.verify_payment(authority, amount)

        if result['success']:
            order.status = 'paid'
            order.paid_at = timezone.now()
            order.save()

            for item in order.items.all():
                item.product.stock -= item.quantity
                item.product.save()

            cart = get_or_create_cart(request)
            cart.items.all().delete()
            request.session['cart_items_count'] = 0

            request.session.pop('payment_authority', None)
            request.session.pop('payment_order_id', None)

            messages.success(request, f'پرداخت موفق! کد پیگیری: {result.get("ref_id", "---")}')
            return redirect('order_detail', order_id=order.id)
        else:
            messages.error(request, f'پرداخت ناموفق: {result["error_message"]}')
            return redirect('order_detail', order_id=order.id)
    else:
        messages.warning(request, 'پرداخت توسط کاربر لغو شد')
        return redirect('order_detail', order_id=order.id)


@login_required
def create_order(request):
    """ایجاد سفارش جدید و هدایت به درگاه پرداخت"""
    if request.method == 'POST':
        cart = get_or_create_cart(request)
        cart_items = cart.items.select_related('product').all()

        if cart_items.count() == 0:
            messages.error(request, 'سبد خرید شما خالی است')
            return redirect('cart')

        for item in cart_items:
            if not item.is_available:
                messages.error(request, f'محصول "{item.product.name}" به تعداد درخواستی موجود نیست')
                return redirect('cart')

        try:
            order = Order.objects.create(
                user=request.user,
                full_name=request.POST.get('full_name'),
                email=request.POST.get('email'),
                phone=request.POST.get('phone'),
                address=request.POST.get('address'),
                province=request.POST.get('province'),
                city=request.POST.get('city'),
                postal_code=request.POST.get('postal_code'),
                order_notes=request.POST.get('order_notes'),
                payment_method=request.POST.get('payment_method', 'online'),
                subtotal=cart.subtotal,
                discount_total=cart.total_discount,
                shipping_cost=0,
                tax_amount=0,
                final_total=cart.final_total
            )

            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    unit_price=cart_item.unit_price,
                    discount_amount=cart_item.total_discount
                )

            print(f"✅ سفارش ایجاد شد: {order.id} - سبد خرید هنوز پر است")

            return redirect('payment_request', order_id=order.id)

        except Exception as e:
            messages.error(request, f'خطا در ثبت سفارش: {str(e)}')
            return redirect('checkout')

    return redirect('checkout')


@login_required
def delete_order(request, order_id):
    """حذف سفارش"""
    if request.method == 'POST':
        try:
            order = get_object_or_404(Order, id=order_id, user=request.user)

            if order.status == 'pending':
                order_number = order.order_number
                order.delete()

                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'status': 'success',
                        'message': f'سفارش #{order_number} حذف شد'
                    })
                else:
                    messages.success(request, f'سفارش #{order_number} حذف شد')
                    return redirect('order_history')
            else:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'status': 'error',
                        'message': 'فقط سفارش‌های در انتظار پرداخت قابل حذف هستند'
                    })
                else:
                    messages.error(request, 'فقط سفارش‌های در انتظار پرداخت قابل حذف هستند')
                    return redirect('order_history')

        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'error',
                    'message': f'خطا در حذف سفارش: {str(e)}'
                })
            else:
                messages.error(request, f'خطا در حذف سفارش: {str(e)}')
                return redirect('order_history')

    return JsonResponse({'status': 'error', 'message': 'درخواست نامعتبر'})


from django.contrib.admin.views.decorators import staff_member_required


@staff_member_required
def admin_orders(request):
    """صفحه مدیریت سفارشات برای ادمین"""
    orders = Order.objects.all().order_by('-created_at')

    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)

    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    paid_orders = Order.objects.filter(status='paid').count()

    context = {
        'orders': orders,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'paid_orders': paid_orders,
        'status_filter': status_filter,
    }
    return render(request, 'shop/admin_orders.html', context)


@staff_member_required
def admin_order_detail(request, order_id):
    """جزئیات سفارش برای ادمین"""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'وضعیت سفارش به {order.get_status_display()} تغییر کرد')

    context = {
        'order': order,
    }
    return render(request, 'shop/admin_order_detail.html', context)


@staff_member_required
def admin_reports(request):
    """گزارش‌های مدیریت"""
    from django.db.models import Sum, Count
    from django.utils import timezone
    from datetime import timedelta

    today = timezone.now().date()
    last_week = today - timedelta(days=7)

    total_orders = Order.objects.count()

    paid_orders = Order.objects.filter(status='paid')
    total_revenue = paid_orders.aggregate(total=Sum('final_total'))['total'] or 0

    total_discount = paid_orders.aggregate(total=Sum('discount_total'))['total'] or 0

    weekly_orders = Order.objects.filter(created_at__date__gte=last_week).count()

    low_stock_products = Product.objects.filter(stock__lt=5)

    print(f"🔍 گزارش‌ها دیباگ:")
    print(f"   کل سفارشات: {total_orders}")
    print(f"   سفارشات پرداخت شده: {paid_orders.count()}")
    print(f"   درآمد کل: {total_revenue}")
    print(f"   تخفیف کل: {total_discount}")
    print(f"   سفارشات هفته: {weekly_orders}")
    print(f"   محصولات کم موجود: {low_stock_products.count()}")

    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_discount': total_discount,
        'weekly_orders': weekly_orders,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'shop/admin_reports.html', context)


def article_list(request):
    """صفحه لیست همه مقالات"""
    articles = Article.objects.filter(is_published=True).order_by('-published_date')

    category_filter = request.GET.get('category', '')
    if category_filter:
        articles = articles.filter(category=category_filter)

    search_query = request.GET.get('q', '')
    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(summary__icontains=search_query)
        )

    paginator = Paginator(articles, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'articles': page_obj,
        'category_choices': Article.CATEGORY_CHOICES,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    return render(request, 'shop/article_list.html', context)


def article_detail(request, slug):
    """صفحه جزئیات مقاله"""
    article = get_object_or_404(Article, slug=slug, is_published=True)

    article.view_count += 1
    article.save()

    related_articles = Article.objects.filter(
        category=article.category,
        is_published=True
    ).exclude(id=article.id)[:3]

    context = {
        'article': article,
        'related_articles': related_articles,
    }
    return render(request, 'shop/article_detail.html', context)


@staff_member_required
def admin_articles(request):
    """مدیریت مقالات برای ادمین"""
    articles = Article.objects.all().order_by('-published_date')

    context = {
        'articles': articles,
    }
    return render(request, 'shop/admin_articles.html', context)


def category_products(request, category_name):
    """نمایش محصولات بر اساس دسته‌بندی با صفحه‌بندی"""

    category_mapping = {
        'strings': ['تار', 'گیتار', 'ویولن', 'سه تار', 'تار'],
        'percussion-drums': ['درام', 'پرکاشن', 'طبل', 'دف', 'درامز'],
        'keyboards-pianos': ['پیانو', 'کیبورد', 'ارگ', 'پیانو دیجیتال'],
        'microphones': ['میکروفون', 'مایک', 'میکروفن'],
        'headphones': ['هدفون', 'هندزفری', 'هدست']
    }

    search_terms = category_mapping.get(category_name, [category_name])

    products = Product.objects.filter(
        is_active=True
    )

    from django.db.models import Q
    query = Q()
    for term in search_terms:
        query |= Q(category__icontains=term)

    products = products.filter(query).order_by('-id')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    category_display_names = {
        'strings': 'تارها',
        'percussion-drums': 'پرکاشن و درام',
        'keyboards-pianos': 'کیبورد و پیانو',
        'microphones': 'میکروفون‌ها',
        'headphones': 'هدفون‌ها'
    }

    category_display_name = category_display_names.get(category_name, category_name)

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    context = {
        'products': page_obj,
        'category_name': category_name,
        'category_display_name': category_display_name,
        'wishlist_status': wishlist_status,
        'cart_items_count': get_cart_items_count(request),
        'results_count': products.count(),
    }

    return render(request, 'shop/category_products.html', context)


def all_products(request):
    """صفحه نمایش تمام محصولات با صفحه‌بندی"""
    print("🎯 DEBUG: تابع all_products فراخوانی شد!")

    products = Product.objects.filter(is_active=True).order_by('-id')
    print(f"🔍 DEBUG: تعداد محصولات: {products.count()}")

    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    context = {
        'products': page_obj,
        'wishlist_status': wishlist_status,
        'cart_items_count': get_cart_items_count(request),
        'results_count': products.count(),
    }

    print(f"🔍 DEBUG: تعداد محصولات در این صفحه: {page_obj.object_list.count()}")
    print(f"🔍 DEBUG: تعداد صفحات: {paginator.num_pages}")

    return render(request, 'shop/all_products.html', context)


def newest_products(request):
    """صفحه همه جدیدترین محصولات"""
    print("🎯 DEBUG: newest_products view called!")
    products = Product.objects.filter(is_new=True, is_active=True).order_by('-id')
    print(f"🔍 DEBUG: Found {products.count()} new products")
    products = Product.objects.filter(is_new=True, is_active=True).order_by('-id')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    context = {
        'products': page_obj,
        'wishlist_status': wishlist_status,
        'cart_items_count': get_cart_items_count(request),
        'results_count': products.count(),
    }
    return render(request, 'shop/category_products.html', context)


def bestseller_products(request):
    """صفحه همه پرفروش‌ترین محصولات"""
    print("🎯 DEBUG: newest_products view called!")
    products = Product.objects.filter(is_new=True, is_active=True).order_by('-id')
    print(f"🔍 DEBUG: Found {products.count()} new products")
    products = Product.objects.filter(is_bestseller=True, is_active=True).order_by('-id')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    context = {
        'products': page_obj,
        'wishlist_status': wishlist_status,
        'cart_items_count': get_cart_items_count(request),
        'results_count': products.count(),
    }
    return render(request, 'shop/category_products.html', context)


def discount_products(request):
    """صفحه همه محصولات تخفیف‌دار"""
    print("🎯 DEBUG: newest_products view called!")
    products = Product.objects.filter(is_new=True, is_active=True).order_by('-id')
    print(f"🔍 DEBUG: Found {products.count()} new products")
    products = Product.objects.filter(discount_percent__gt=0, is_active=True).order_by('-discount_percent')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    wishlist_status = {}
    if request.user.is_authenticated:
        user_wishlist = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_status = {product_id: True for product_id in user_wishlist}

    context = {
        'products': page_obj,
        'wishlist_status': wishlist_status,
        'cart_items_count': get_cart_items_count(request),
        'results_count': products.count(),
    }
    return render(request, 'shop/category_products.html', context)
