
from urllib import response
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.views import View

from carts.mixins import CartMixin
from carts.models import Cart
from carts.utils import get_user_carts
from goods.models import Products, Variant

class CartAddView(CartMixin, View):
    def post(self, request):
        product_id = request.POST.get("product_id")
        variant_id = request.POST.get("variant_id")

        product = None
        variant = None

        if variant_id:
            variant = Variant.objects.get(id=variant_id)
            product = variant.product
        elif product_id:
            product = Products.objects.get(id=product_id)

        cart = self.get_cart(request, product=product, variant=variant)

        if cart:
            cart.quantity += 1
            cart.save()
        else:
            Cart.objects.create(
                user=request.user if request.user.is_authenticated else None,
                session_key=request.session.session_key if not request.user.is_authenticated else None,
                product=product,
                variant=variant,
                quantity=1
            )

        # Получаем обновлённый cart (если он только что создан)
        cart = self.get_cart(request, product=product, variant=variant)

        # Рендерим HTML-фрагмент с блоком - quantity +
        try:
            cart_item_html = render_to_string(
                'carts/includes/cart_item_button.html',
                {
                    'product': product,
                    'variant': variant  # 👈 добавляем обязательно
                },
                request=request
            )
        except Exception as e:
            cart_item_html = ''
            print("⚠️ Ошибка рендера cart_item_button:", e)

        response_data = {
            "message": "Товар добавлен в корзину",
            "cart_items_html": self.render_cart(request),
            "cart_item_button_html": cart_item_html,
            "product_id": product.id,
        }
        return JsonResponse(response_data)
    
    
class CartChangeView(CartMixin, View):
    def post(self, request):
        cart_id = request.POST.get("cart_id")
        cart = self.get_cart(request, cart_id=cart_id)

        quantity = int(request.POST.get("quantity"))

        if quantity == 0:
            cart.delete()
        else:
            cart.quantity = quantity
            cart.save()

        if cart.variant:
            max_quantity = cart.variant.quantity
        else:
            max_quantity = cart.product.quantity

        if quantity > max_quantity:
            quantity = max_quantity

        product = cart.variant.product if cart.variant else cart.product

        cart_item_button_html = render_to_string(
            'carts/includes/cart_item_button.html',
            {'product': product},
            request=request
        )

        response_data = {
            "message": "Количество изменено",
            "quantity": quantity,
            "product_id": product.id,
            "cart_item_button_html": cart_item_button_html,
            "cart_items_html": self.render_cart(request),
        }

        return JsonResponse(response_data)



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
        }

        return JsonResponse(response_data)
    
def get_cart_button(request):
    variant_id = request.GET.get("variant_id")
    variant = Variant.objects.get(id=variant_id)

    html = render_to_string(
        "carts/includes/cart_item_button.html",
        {"product": variant.product, "variant": variant},
        request=request
    )

    return JsonResponse({
        "html": html,
        "stock": variant.quantity,  # 👈 ЭТО ОБЯЗАТЕЛЬНО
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