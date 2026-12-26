from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from cart.models import CartItem
from .models import Order, OrderItem

@login_required
@require_POST
def place_order(request):
    cart_items = CartItem.objects.filter(user=request.user)

    if not cart_items:
        messages.error(request, 'سبد خریدت خالیه.')
        return redirect('cart_detail')

    with transaction.atomic():
        for item in cart_items:
            if item.quantity > item.product.stock:
                messages.error(request, 'موجودی بعضی محصول‌ها کافی نیست.')
                return redirect('cart_detail')

        order = Order.objects.create(user=request.user)

        for item in cart_items:
            product = item.product
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item.quantity,
                price=product.price,
            )
            product.stock = product.stock - item.quantity
            product.save()

        cart_items.delete()

    messages.success(request, 'سفارشت ثبت شد.')
    return redirect('cart_detail')

@login_required
def order_list(request):
    orders = Order.objects.filter(user = request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {"orders" : orders})
