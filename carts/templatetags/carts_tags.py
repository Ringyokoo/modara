import re
from django import template

from carts.models import Cart
from carts.utils import get_user_carts

register = template.Library()

@register.simple_tag()
def user_carts(request):
    return get_user_carts(request)

@register.filter
def get_cart_item(cart_items, product):
    return next((item for item in cart_items if item.product_id == product.id), None)