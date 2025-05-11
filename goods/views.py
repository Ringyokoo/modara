from django.shortcuts import render
from django.http import Http404

from goods.models import Products


def catalog(request, category_slug=None, subcategory_slug=None):

    # if category_slug == 'all':
    #     goods = Products.objects.all()
    # else:
    #     goods = Products.objects.filter(category__slug=category_slug)
    #     if not goods.exists():
    #         raise Http404("Товары не найдены")

    goods = Products.objects.all()

    if category_slug and category_slug != 'all':
        goods = goods.filter(category__slug=category_slug)

    if subcategory_slug:
        goods = goods.filter(subcategory__slug=subcategory_slug)


    context = {
        "title": "Каталог",
        "goods": goods,
    }

    return render(request, "goods/catalog.html", context)


def product(request, product_slug):

    product = Products.objects.get(slug=product_slug)

    context = {
        'product': product
    }

    return render(request, "goods/product.html", context)
