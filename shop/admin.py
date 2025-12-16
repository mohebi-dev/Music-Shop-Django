from django.contrib import admin
from .models import Product, ProductImage,Article

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3

class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_new', 'is_bestseller']
    list_filter = ['category', 'is_new', 'is_bestseller']
    search_fields = ['name', 'description']
    inlines = [ProductImageInline]

admin.site.register(Product, ProductAdmin)


class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'published_date', 'is_published', 'view_count']
    list_filter = ['category', 'is_published', 'published_date']
    search_fields = ['title', 'content', 'summary']
    prepopulated_fields = {'slug': ('title',)}

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)


admin.site.register(Article, ArticleAdmin)

