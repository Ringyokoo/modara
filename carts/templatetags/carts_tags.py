from django import template

from carts.models import Cart
from carts.utils import get_user_carts

register = template.Library()

@register.simple_tag()
def user_carts(request):
    return get_user_carts(request)

@register.filter
def get_cart_item(cart_items, obj):
    """
    Возвращает Cart-объект по продукту (если товар без размеров) или по variant (если с размерами).
    """
    if hasattr(obj, 'size'):
        # Это Variant
        return next((item for item in cart_items if item.variant_id == obj.id), None)
    else:
        # Это Product
        return next((item for item in cart_items if item.product_id == obj.id and item.variant_id is None), None)