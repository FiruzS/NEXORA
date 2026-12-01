def cart_total(request):
    cart = request.session.get('cart', {})
    total = sum(cart.values())
    return {'cart_total_items': total}