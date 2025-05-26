from django.db.models import Sum
from carts.models import Cart


def get_user_carts(request):
    if request.user.is_authenticated:
       return Cart.objects.filter(user=request.user).select_related('product')
    
    if not request.session.session_key:
        request.session.create()
    return Cart.objects.filter(session_key=request.session.session_key).select_related('product')

def get_total_qty(request) -> int:
    """Возвращает общее количество товаров в корзине (для user или session)."""
    if request.user.is_authenticated:
        qs = Cart.objects.filter(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        qs = Cart.objects.filter(session_key=request.session.session_key)

    return qs.aggregate(Sum("quantity"))["quantity__sum"] or 0