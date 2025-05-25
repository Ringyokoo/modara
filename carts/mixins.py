from django.template.loader import render_to_string
from django.urls import reverse

from carts.models import Cart
from carts.utils import get_user_carts


class CartMixin:
    def get_cart(self, request, product=None, variant=None, cart_id=None):
        """
        Возвращает объект Cart по:
        - cart_id, если передан
        - variant, если есть
        - иначе по product
        """
        if request.user.is_authenticated:
            query_kwargs = {"user": request.user}
        else:
            query_kwargs = {"session_key": request.session.session_key}

        if not query_kwargs.get("session_key") and not request.user.is_authenticated:
            request.session.save()
            query_kwargs["session_key"] = request.session.session_key

        if cart_id:
            query_kwargs["id"] = cart_id
        elif variant:
            query_kwargs["variant"] = variant
            query_kwargs["product"] = variant.product
        elif product:
            query_kwargs["product"] = product
        else:
            return None

        return Cart.objects.filter(**query_kwargs).first()

    def render_cart(self, request):
        user_cart = get_user_carts(request)
        context = {"carts": user_cart}

        referer = request.META.get("HTTP_REFERER", "")
        if reverse("orders:create_order") in referer:
            context["orders"] = True

        return render_to_string("carts/includes/included_cart.html", context, request=request)
