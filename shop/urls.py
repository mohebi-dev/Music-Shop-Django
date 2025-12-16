from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.index, name='index'),


    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/logout/', views.custom_logout, name='logout'),


    path('dashboard/', views.dashboard, name='dashboard'),


    path('wishlist/toggle/<int:product_id>/', views.simple_toggle_wishlist, name='simple_wishlist'),
    path('wishlist/', views.wishlist_page, name='wishlist'),


    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/summary/', views.get_cart_summary, name='cart_summary'),


    path('checkout/', views.checkout, name='checkout'),
    path('order/create/', views.create_order, name='create_order'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/', views.order_history, name='order_history'),

    path('admin/orders/', views.admin_orders, name='admin_orders'),
    path('admin/orders/<int:order_id>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin/reports/', views.admin_reports, name='admin_reports'),
    path('admin/articles/', views.admin_articles, name='admin_articles'),

    path('payment/<int:order_id>/', views.payment_page, name='payment_page'),
    path('payment/process/<int:order_id>/', views.process_payment, name='process_payment'),
    path('payment/request/<int:order_id>/', views.create_payment_request, name='payment_request'),
    path('payment/verify/', views.payment_verify, name='payment_verify'),

    path('blog/', views.article_list, name='article_list'),
    path('blog/<slug:slug>/', views.article_detail, name='article_detail'),


    path('products/all/', views.all_products, name='all_products'),
    path('products/new/', views.newest_products, name='newest_products'),
    path('products/bestsellers/', views.bestseller_products, name='bestseller_products'),
    path('products/discounts/', views.discount_products, name='discount_products'),
    path('products/<str:category_name>/', views.category_products, name='category_products'),  # فقط یک بار


    path('search/', views.search_products, name='search'),

    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
]