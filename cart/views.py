from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from products.models import Product
from .models import CartItem
from django.contrib import messages

@login_required
@require_POST
@login_required
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.stock > 0:
        item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        if created:
            messages.success(request, 'به سبد خرید اضافه شد.')
        elif item.quantity < product.stock:
            item.quantity += 1
            item.save()
            messages.success(request, 'تعدادش توی سبد بیشتر شد.')
        else:
            messages.warning(request, 'بیشتر از این موجود نیست.')
    return redirect('product_detail', product_id=product.id)

@login_required
def cart_detail(request):
    cart_item = CartItem.objects.filter(user = request.user)
    total = 0
    for item in cart_item:
        total = total + item.total_price
    return render(request, 'cart/cart_detail.html', {'cart_items': cart_item, 'total': total})

@login_required
@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user = request.user)
    item.delete()
    return redirect('cart_detail')

