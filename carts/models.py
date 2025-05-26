from tabnanny import verbose
from django.db import models

from goods.models import Products, Variant
from users.models import User

class CartQuesryset(models.QuerySet):
    
    def total_price(self):
        return sum(cart.product_price() for cart in self)
    
    def total_quantity(self):
        return self.aggregate(models.Sum("quantity"))["quantity__sum"] or 0


class Cart(models.Model):
    user = models.ForeignKey(to=User, on_delete=models.CASCADE, blank=True, null=True, verbose_name='Пользователь')
    product = models.ForeignKey(to=Products, on_delete=models.CASCADE, verbose_name='Товар', null=True)
    variant = models.ForeignKey(to=Variant, on_delete=models.CASCADE, verbose_name='Вариант', null=True, blank=True)
    is_available = models.BooleanField(default=True)
    quantity = models.PositiveSmallIntegerField(default=0, verbose_name='Количество')
    session_key = models.CharField(max_length=32, blank=True, null=True)
    created_timestamp = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        db_table = 'cart'
        verbose_name = "Корзину"
        verbose_name_plural = "Корзина"
        ordering = ["-created_timestamp"]

    objects = CartQuesryset().as_manager()

    def product_price(self):
        if self.variant:
            return (self.variant.price or self.variant.product.sell_price()) * self.quantity
        return self.product.sell_price() * self.quantity

    def __str__(self):
        base = self.variant.product.name if self.variant else self.product.name
        size = f" ({self.variant.size.name})" if self.variant else ""
        user = self.user.username if self.user else "Анонимная корзина"
        return f'{user} | Товар {base}{size} | Кол-во {self.quantity}'