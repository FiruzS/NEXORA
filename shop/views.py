from django.shortcuts import render
from .models import Product, Order, OrderItem
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from .forms import CheckoutForm, RegisterForm, LoginForm, UserEditForm
from django.contrib.auth import login
from django.contrib.auth import authenticate
from django.contrib.auth import logout

def catalog_view(request):
    products = Product.objects.all()
    return render(request, 'shop/catalog.html', {'products': products})


def product_detail_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'shop/product.html', {'product': product})


def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    cart_total_price = 0
    cart_total_items = 0
    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=product_id).first()
        if product:
            cart_items.append({'product': product, 'quantity': quantity})
            cart_total_price += product.price * quantity
            cart_total_items += quantity
    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'cart_total_price': cart_total_price,
        'cart_total_items': cart_total_items
    })

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart
    return redirect('cart')

def home_view(request):
    products = Product.objects.all()[:4]
    return render(request, 'shop/index.html', {'products': products})



def checkout_view(request):
    if not request.user.is_authenticated:
        return redirect('/login/?next=/checkout/')
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            cart = request.session.get('cart', {})
            for product_id, quantity in cart.items():
                product = Product.objects.get(id=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )
            request.session['cart'] = {}
            return redirect('home')

    else:
        form = CheckoutForm()  # Если это GET-запрос, создаём пустую форму
    cart = request.session.get('cart', {})
    cart_items = []
    cart_total_price = 0

    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=product_id).first()
        if product:
            cart_items.append({'product': product, 'quantity': quantity})
            cart_total_price += product.price * quantity

    return render(request, 'shop/checkout.html', {
        'form': form,
        'cart_items': cart_items,
        'cart_total_price': cart_total_price
    })


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'shop/register.html', {'form': form})


def login_view(request):
    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = "Неверный логин или пароль"

    form = LoginForm()
    return render(request, 'shop/login.html', {'form': form, 'error': error})

def logout_view(request):
    logout(request)
    return redirect('home')


def orders_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/orders.html', {'orders': orders})


def add_to_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])
    if product_id not in wishlist:
        wishlist.append(product_id)
        request.session['wishlist'] = wishlist
    return redirect('cart')

def wishlist_view(request):
    wishlist_ids = request.session.get('wishlist', [])
    products = Product.objects.filter(id__in=wishlist_ids)
    return render(request, 'shop/wishlist.html', {'products': products})


def remove_from_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])
    if product_id in wishlist:
        wishlist.remove(product_id)
        request.session['wishlist'] = wishlist
    return redirect('wishlist')


def about_view(request):
    return render(request, 'shop/about.html')

def delivery_view(request):
    return render(request, 'shop/delivery.html')

def contacts_view(request):
    return render(request, 'shop/contacts.html')

def news_view(request):
    return render(request, 'shop/news.html')


def account_view(request):
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('account')
    else:
        form = UserEditForm(instance=request.user)

    return render(request, 'shop/account.html', {'form': form})


def update_cart(request, product_id, action):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        if action == 'plus':
            cart[product_id_str] += 1
        elif action == 'minus':
            cart[product_id_str] -= 1
            if cart[product_id_str] <= 0:
                del cart[product_id_str]

    request.session['cart'] = cart
    return redirect('cart')


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        del cart[product_id_str]

    request.session['cart'] = cart
    return redirect('cart')
