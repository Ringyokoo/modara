from django import template

from carts.models import Cart
from carts.utils import get_user_carts

register = template.Library()

@register.simple_tag()
def user_carts(request):
    return get_user_carts(request)

@register.filter
def get_cart_item(cart_items, obj):
    # если передан variant — ищем по variant
    if hasattr(obj, "size"):  # признак что это Variant
        return next((item for item in cart_items if item.variant_id == obj.id), None)
    # иначе ищем по product
    return next((item for item in cart_items if item.product_id == obj.id and item.variant is None), None)

@register.simple_tag(takes_context=True)
def qty_in_cart(context, variant):
    """
    Возвращает количество выбранного variant, уже лежащее в корзине
    для текущего пользователя / анонимной сессии.
    """
    request = context["request"]

    if request.user.is_authenticated:
        qs = Cart.objects.filter(user=request.user, variant=variant)
    else:
        if not request.session.session_key:
            request.session.save()
        qs = Cart.objects.filter(session_key=request.session.session_key,
                                 variant=variant)

    cart_obj = qs.first()
    return cart_obj.quantity if cart_obj else 0