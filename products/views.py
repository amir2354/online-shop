from django.shortcuts import render, get_object_or_404
from .models import Product, Category

def showproduct(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    selected = request.GET.get('category')
    if selected:
        products = products.filter(category_id=selected)
    return render(request, 'products/product_list.html', {'products': products, 'categories': categories, 'selected': selected})


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'products/product_detail.html', {'product': product})

def showcategory(request):
    categories = Category.objects.all()
    return render(request, 'products/product_category.html', {'categories' : categories})

def home(request):
    featured = list(
        Product.objects.filter(stock__gt=0)
        .select_related("category")
        .order_by("-id")[:6]
    )
    hero_product = None
    for product in featured:
        if product.image:
            hero_product = product
            break
    return render(request, "home.html", {
        "shop_url": "/product/show",
        "categories": Category.objects.all(),
        "featured": featured,
        "hero_product": hero_product,
    })
