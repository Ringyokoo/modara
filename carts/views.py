
from urllib import response
from django.db.models import Sum
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.views import View

from carts.mixins import CartMixin
from carts.models import Cart
from carts.utils import get_total_qty, get_user_carts
from goods.models import Products, Variant

# безопасность-помощник
def _safe_qty(requested, stock):
    if requested >= stock:
        return stock, False     # 2-й результат: можно ли ещё увеличивать
    return requested, True

class CartAddView(CartMixin, View):
    def post(self, request):
        variant_id = request.POST.get("variant_id")
        product_id = request.POST.get("product_id")

        variant = Variant.objects.filter(id=variant_id).first() if variant_id else None
        product = variant.product if variant else Products.objects.filter(id=product_id).first()

        if not product:
            return JsonResponse({"error": "product not found"}, status=400)

        cart = self.get_cart(request, product=product, variant=variant)

        if cart:
            cart.quantity += 1
            cart.save()
        else:
            cart = Cart.objects.create(
                user=request.user if request.user.is_authenticated else None,
                session_key=request.session.session_key if not request.user.is_authenticated else None,
                product=product,
                variant=variant,
                quantity=1
            )

        # итоговое обновление
        html = render_to_string(
            'carts/includes/cart_item_button.html',
            {'product': product, 'variant': variant},
            request=request
        )

        return JsonResponse({
            "message": "Товар добавлен в корзину",
            "cart_items_html": self.render_cart(request),
            "cart_item_button_html": html,
            "product_id": product.id,
            "variant_id": variant.id if variant else None,
            "qty_in_cart": cart.quantity,
            "can_increment": cart.quantity < (variant.quantity if variant else product.quantity),
            "total_qty": get_total_qty(request),
            "cart_id": cart.id,
        })


class CartChangeView(CartMixin, View):
    def post(self, request):
        cart = self.get_cart(request, cart_id=request.POST.get("cart_id"))
        if not cart:
            return JsonResponse({"error": "no cart"}, status=404)

        requested = int(request.POST.get("quantity"))
        stock     = cart.variant.quantity if cart.variant else cart.product.quantity
        new_qty, can_inc = _safe_qty(requested, stock)

        product, variant, cart_id = cart.product, cart.variant, cart.id

        if new_qty == 0:
            cart.delete()
            html = render_to_string(
                "carts/includes/cart_item_button.html",
                {"product": product, "variant": variant},
                request=request,
            )
            qty_in_cart = 0
        else:
            cart.quantity = new_qty
            cart.save()
            html = render_to_string(
                "carts/includes/cart_item_button.html",
                {"product": product, "variant": variant},
                request=request,
            )
            qty_in_cart = new_qty

        return JsonResponse({
            "message": "Количество обновлено",
            "quantity": new_qty,
            "product_id": product.id,
            "variant_id": variant.id if variant else None,
            "cart_item_button_html": html,
            "cart_items_html": self.render_cart(request),
            "can_increment": can_inc,
            "total_qty": get_total_qty(request),
            "cart_id": cart_id,
            "qty_in_cart": qty_in_cart,      # для бейджа!
        })



class CartRemoveView(CartMixin, View):
    def post(self, request):
        cart_id = request.POST.get("cart_id")
        cart = self.get_cart(request, cart_id=cart_id)
        quantity = cart.quantity

        product = cart.variant.product if cart.variant else cart.product
        cart.delete()

        cart_item_button_html = render_to_string(
            'carts/includes/cart_item_button.html',
            {'product': product},
            request=request
        )

        response_data = {
            "message": "Товар удален из корзины",
            "quantity_deleted": quantity,
            "cart_items_html": self.render_cart(request),
            "cart_item_button_html": cart_item_button_html,
            "product_id": product.id,
            "variant_id": cart.variant.id if cart.variant else None,
            "cart_id": cart.id,
            "total_qty": get_total_qty(request),
            "qty_in_cart": 0,
        }

        return JsonResponse(response_data)

def get_cart_button(request):
    variant = Variant.objects.get(id=request.GET.get("variant_id"))
    html = render_to_string(
        "carts/includes/cart_item_button.html",
        {"product": variant.product, "variant": variant},
        request=request,
    )
    return JsonResponse({
        "html": html,
        "stock": variant.quantity,
        "qty_in_cart": Cart.objects.filter(variant=variant).first().quantity if
                       Cart.objects.filter(variant=variant).exists() else 0,
        "var_price": variant.price,
    })

    

# def cart_add(request):

#     product_id = request.POST.get("product_id")
#     product = Products.objects.get(id=product_id)

#     if request.user.is_authenticated:
#         carts = Cart.objects.filter(user=request.user, product=product)

#         if carts.exists():
#             cart = carts.first()
#             if cart:
#                 cart.quantity += 1
#                 cart.save()
#         else:
#             Cart.objects.create(user=request.user, product=product, quantity = 1)
#     else:
#         carts = Cart.objects.filter(
#             session_key=request.session.session_key, product=product)

#         if carts.exists():
#             cart = carts.first()
#             if cart:
#                 cart.quantity += 1
#                 cart.save()
#         else:
#             Cart.objects.create(
#                 session_key=request.session.session_key, product=product, quantity=1)

#     user_cart = get_user_carts(request)
#     cart_items_html = render_to_string(
#         "carts/includes/included_cart.html", {"carts": user_cart}, request=request
#     )

#     response_data = {
#         "message": "Товар добавлен в корзину",
#         'cart_items_html': cart_items_html
#     }

#     return JsonResponse(response_data)


# def cart_change(request):

#     cart_id = request.POST.get("cart_id")
#     quantity = request.POST.get("quantity")

#     cart = Cart.objects.get(id=cart_id)

#     cart.quantity = quantity
#     cart.save()


#     user_cart = get_user_carts(request)

#     context = {"carts": user_cart}

#     referer = request.META.get('HTTP_REFERER')
#     if reverse('orders:create_order') in referer:
#         context["orders"] = True

#     cart_items_html = render_to_string(
#         "carts/includes/included_cart.html", context, request=request
#     )

#     response_data = {
#         'cart_items_html': cart_items_html,
#         "quantity": quantity,
#     }

#     return JsonResponse(response_data)


# def cart_remove(request):

#     cart_id = request.POST.get("cart_id")

#     cart = Cart.objects.get(id=cart_id)
#     quantity = cart.quantity
#     cart.delete()


#     user_cart = get_user_carts(request)

#     context = {"carts": user_cart}

#     # if referer page is create_order add key orders: True to context
#     referer = request.META.get('HTTP_REFERER')
#     if reverse('orders:create_order') in referer:
#         context["orders"] = True

#     cart_items_html = render_to_string(
#          "carts/includes/included_cart.html", context, request=request
#     )

#     response_data = {
#         "message": "Товар удален из корзины",
#         'cart_items_html': cart_items_html,
#         "quantity_deleted": quantity,
#     }

#     return JsonResponse(response_data)