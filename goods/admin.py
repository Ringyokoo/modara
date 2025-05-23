from django.contrib import admin

from goods.models import Categories, Products, SubCategory

# admin.site.register(Categories)
# admin.site.register(Product)


@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name"]
    search_fields = ["name"]
    list_filter = ["name"]


@admin.register(Products)
class ProductAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name", "quantity", "price", "discount"]
    list_editable = ["quantity", "price", "discount"]
    search_fields = ["name", "description"]
    list_filter = ["discount", "quantity", "category", "subcategory"]
    fields = [
        "name",
        "category",
        "subcategory",
        "gender",
        "slug",
        "description",
        "image",
        ("price", "discount"),
        "quantity",
    ]


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name", "category", "gender"]
    list_editable = ["category", "gender"]
    search_fields = ["name", "category", "gender"]
    list_filter = ["name", "category", "gender"]
