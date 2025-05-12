from django.core.paginator import Paginator
from django.shortcuts import get_list_or_404, render
from django.http import Http404

from goods.models import Products
from goods.utils import q_search


def catalog(request, category_slug=None, subcategory_slug=None):

    # if category_slug == 'all':
    #     goods = Products.objects.all()
    # else:
    #     goods = Products.objects.filter(category__slug=category_slug)
    #     if not goods.exists():
    #         raise Http404("Товары не найдены")

    page = request.GET.get('page', 1)
    on_sale = request.GET.get('on_sale', None)
    order_by = request.GET.get('order_by', None)
    query = request.GET.get('q', None)

    # goods = Products.objects.all()

    # if gender:
    #     goods = goods.filter(subcategory__gender=gender)

    if category_slug == 'all':
        goods = Products.objects.all()
    elif query:
        goods = q_search(query)
    else:
        goods_queryset = Products.objects.filter(category__slug=category_slug)
        if not goods_queryset.exists():
            raise Http404("Товары не найдены")
        goods = goods_queryset

    if subcategory_slug:
        goods = Products.objects.filter(subcategory__slug=subcategory_slug)

    if on_sale:
        goods = goods.filter(discount__gt=0)
    if order_by and order_by != 'default':
        goods = goods.order_by(order_by)
    

    
    paginator = Paginator(goods, 2)
    current_page = paginator.page(int(page))


    context = {
        "title": "Каталог",
        "goods": current_page,
        "slug_url": category_slug,
        "sub_slug_url": subcategory_slug,
    }

    return render(request, "goods/catalog.html", context)


def product(request, product_slug):

    product = Products.objects.get(slug=product_slug)

    context = {
        'product': product
    }

    return render(request, "goods/product.html", context)
