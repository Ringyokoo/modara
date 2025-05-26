from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db import models, transaction
from django.forms import ValidationError
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import FormView
from django.db.models import Sum, F

from carts.models import Cart
from orders.forms import CreateOrderForm
from orders.models import Order, OrderItem


class CreateOrderView(LoginRequiredMixin, FormView):
    template_name = "orders/create_order.html"
    form_class    = CreateOrderForm
    success_url   = reverse_lazy("users:profile")

    # -------------------------------------------------- initial
    def get_initial(self):
        initial = super().get_initial()
        initial["first_name"] = self.request.user.first_name
        initial["last_name"]  = self.request.user.last_name
        return initial

    # -------------------------------------------------- valid
    def form_valid(self, form):
        user = self.request.user
        session_key = self.request.session.session_key

        carts = Cart.objects.filter(
            models.Q(user=user) | models.Q(session_key=session_key)
        )

        if not carts.exists():
            messages.error(self.request, "Корзина пуста!")
            return redirect("orders:create_order")

        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user              = user,
                    phone_number      = form.cleaned_data["phone_number"],
                    requires_delivery = form.cleaned_data["requires_delivery"],
                    delivery_address  = form.cleaned_data["delivery_address"],
                    payment_on_get    = form.cleaned_data["payment_on_get"],
                )

                for cart in carts.select_related("product", "variant"):
                    # определяем объект, в котором храним реальный остаток
                    stock_obj = cart.variant if cart.variant else cart.product
                    if stock_obj.quantity < cart.quantity:

                        cart.is_available = False
                        cart.save(update_fields=["is_available"])

                        raise ValidationError(
                            f"Товара «{stock_obj}» осталось лишь {stock_obj.quantity} шт."
                        )

                    OrderItem.objects.create(
                        order    = order,
                        product  = cart.product,
                        variant  = cart.variant,
                        name     = cart.product.name,
                        price    = cart.product.sell_price(),
                        quantity = cart.quantity,
                    )

                    # уменьшаем число на складе
                    stock_obj.quantity = models.F("quantity") - cart.quantity
                    stock_obj.save(update_fields=["quantity"])

                carts.delete()

        except ValidationError as err:
            messages.error(self.request, err.message)
            return redirect("orders:create_order")

        messages.success(self.request, "Заказ успешно оформлен!")
        return redirect(self.success_url)

    # -------------------------------------------------- invalid form
    def form_invalid(self, form):
        messages.error(self.request, "Заполните все обязательные поля.")
        return redirect("orders:create_order")

    # -------------------------------------------------- context
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["title"] = "Оформление заказа"
        ctx["order"] = True
        return ctx



# @login_required
# def create_order(request):
#     if request.method == 'POST':
#         form = CreateOrderForm(data=request.POST)
#         if form.is_valid():
#             try:
#                 with transaction.atomic():
#                     user = request.user
#                     cart_items = Cart.objects.filter(user=user)

#                     if cart_items.exists():
#                         # Создать заказ
#                         order = Order.objects.create(
#                             user=user,
#                             phone_number=form.cleaned_data['phone_number'],
#                             requires_delivery=form.cleaned_data['requires_delivery'],
#                             delivery_address=form.cleaned_data['delivery_address'],
#                             payment_on_get=form.cleaned_data['payment_on_get'],
#                         )
#                         # Создать заказанные товары
#                         for cart_item in cart_items:
#                             product=cart_item.product
#                             name=cart_item.product.name
#                             price=cart_item.product.sell_price()
#                             quantity=cart_item.quantity


#                             if product.quantity < quantity:
#                                 raise ValidationError(f'Недостаточное количество товара {name} на складе\
#                                                        В наличии - {product.quantity}')

#                             OrderItem.objects.create(
#                                 order=order,
#                                 product=product,
#                                 name=name,
#                                 price=price,
#                                 quantity=quantity,
#                             )
#                             product.quantity -= quantity
#                             product.save()

#                         # Очистить корзину пользователя после создания заказа
#                         cart_items.delete()

#                         messages.success(request, 'Заказ оформлен!')
#                         return redirect('user:profile')
#             except ValidationError as e:
#                 messages.success(request, str(e))
#                 return redirect('orders:create_order')
#     else:
#         initial = {
#             'first_name': request.user.first_name,
#             'last_name': request.user.last_name,
#             }

#         form = CreateOrderForm(initial=initial)

#     context = {
#         'title': 'ModARa - Оформление заказа',
#         'form': form,
#         'order': True,
#     }
#     return render(request, 'orders/create_order.html', context=context)