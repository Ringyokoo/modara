from django.db.models.signals import post_save
from django.dispatch import receiver

from goods.models import Products, Variant
from carts.models import Cart


@receiver(post_save, sender=Variant)
def mark_zero_stock_in_carts(sender, instance, **kwargs):
    """
    Если остаток варианта ушёл в 0, помечаем все Cart-ы как недоступные.
    """
    # гарантируем, что у instance «живое» число из БД
    instance.refresh_from_db(fields=["quantity"])

    if instance.quantity == 0:
        (Cart.objects
             .filter(variant=instance, is_available=True)
             .update(is_available=False))
        
@receiver(post_save, sender=Products)
def mark_zero_stock_product(sender, instance, **kwargs):
    instance.refresh_from_db(fields=["quantity"])
    if instance.quantity == 0:
        (Cart.objects
             .filter(product=instance, variant__isnull=True, is_available=True)
             .update(is_available=False))
