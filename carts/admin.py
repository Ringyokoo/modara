from django.contrib import admin

from carts.models import Cart

# admin.site.register(Cart)

class CartTabAdmin(admin.TabularInline):
    model = Cart
    fields = "product",  "variant", "quantity","created_timestamp"
    search_fields = "product", "quantity","created_timestamp"
    readonly_fields = ("created_timestamp",)
    extra = 1

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = [ "user_display", "variant", "product_category","product_subcategory", "quantity", "created_timestamp",]
    search_fields = [ "user", "product", "quantity", ]
    list_filter = [ "created_timestamp", "user", "product", ]

    def user_display(self, obj):
        if obj.user:
            return str(obj.user)
        return "Анонимный пользователь"
    
    def product_category(self, obj):
        return str(obj.product.category)
    
    def product_subcategory(self, obj):
        return str(obj.product.subcategory)

    # user_display and product_display alter name of columns in admin panel
    user_display.short_description = "Пользователь"
    product_category.short_description = "Категория"
    product_subcategory.short_description = "Подкатегория"