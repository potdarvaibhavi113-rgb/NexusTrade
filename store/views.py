from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.db.models import Q # For searching

def product_list(request):
    query = request.GET.get('search')
    if query:
        # Searches name OR description
        products = Product.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    else:
        products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})

@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    order, created = Order.objects.get_or_create(user=request.user, ordered=False)
    order_item, created = OrderItem.objects.get_or_create(order=order, product=product)
    
    if not created:
        order_item.quantity += 1
        order_item.save()
    return redirect('cart')

@login_required
def cart(request):
    order = Order.objects.filter(user=request.user, ordered=False).first()
    total_price = 0
    if order:
        # Calculate the actual total: price * quantity for every item
        total_price = sum(item.product.price * item.quantity for item in order.items.all())
    
    return render(request, 'store/cart.html', {
        'order': order, 
        'total_price': total_price
    })

