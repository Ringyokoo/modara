from django.contrib import admin

from goods.models import Categories, Products, SubCategory, Variant, Size

# admin.site.register(Categories)
# admin.site.register(Product)


@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display  = ('name', 'category', 'order')
    list_filter   = ('category',)
    search_fields = ('name',)
    ordering      = ('category', 'order')

class VariantInline(admin.TabularInline):
    model  = Variant
    extra  = 0
    fields = ('size', 'sku', 'price', 'quantity')
    autocomplete_fields = ('size',)

    # показываем только размеры нужной категории
    def formfield_for_foreignkey(self, db_field, request=None, **kwargs):
        if db_field.name == 'size' and request._obj_:
            kwargs["queryset"] = Size.objects.filter(category=request._obj_.category)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name"]
    search_fields = ["name"]
    list_filter = ["name"]


@admin.register(Products)
class ProductAdmin(admin.ModelAdmin):
    inlines = [VariantInline]
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name", "quantity", "price", "discount"]
    list_editable = ["quantity", "price", "discount"]
    search_fields = ["name", "description"]
    list_filter = ["discount", "quantity", "category", "subcategory"]
    # fields = [
    #     "name",
    #     "category",
    #     "subcategory",
    #     "gender",
    #     "slug",
    #     "description",
    #     "composition",
    #     "color",
    #     "sizes",
    #     "link",
    #     "image",
    #     ("price", "discount"),
    #     "quantity",
    # ]

    def get_form(self, request, obj=None, **kwargs):
        request._obj_ = obj
        return super().get_form(request, obj, **kwargs)


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name", "category", "gender"]
    list_editable = ["category", "gender"]
    search_fields = ["name", "category", "gender"]
    list_filter = ["name", "category", "gender"]
