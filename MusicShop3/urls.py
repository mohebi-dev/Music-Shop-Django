from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.contrib.auth import views as auth_views
from shop.forms import BootstrapLoginForm

urlpatterns = [

    path('', include('shop.urls')),
    path('admin/', admin.site.urls),


    path('accounts/', include('django.contrib.auth.urls')),

    # مسیر تست
    path('test/', lambda request: HttpResponse("تست موفق"), name='test'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
