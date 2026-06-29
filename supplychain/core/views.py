from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import Product, Category, ProductVariant, UserProfile, ProductReview, Enquiry, Order
from .forms import CustomUserCreationForm, UserUpdateForm, UserProfileForm, ProductReviewForm
from django.contrib.auth.models import User
from django.db.models import Q

def index(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True).prefetch_related('variants')
    
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()
    
    # Combine 3 items of each main category for the popular section
    popular_khakhra = list(products.filter(category__name__icontains='khakhra').order_by('?')[:3])
    popular_chakri = list(products.filter(category__name__icontains='chakri').order_by('?')[:3])
    popular_gathiya = list(products.filter(category__name__icontains='gathiya').order_by('?')[:3])
    
    popular_products = popular_khakhra + popular_chakri + popular_gathiya
    
    return render(request, 'core/index.html', {
        'products': products,
        'popular_products': popular_products,
        'categories': categories,
        'search_query': query,
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    variants = product.variants.all()
    # Fetch recommendations from the same category
    recommendations = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id).prefetch_related('variants').order_by('?')[:5]
    
    return render(request, 'core/product_detail.html', {
        'product': product,
        'variants': variants,
        'recommendations': recommendations,
    })

def signup_view(request):
    next_url = request.GET.get('next')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Save mobile number to UserProfile
            profile, created = UserProfile.objects.get_or_create(user=user)
            mobile_number = form.cleaned_data.get('mobile_number')
            if mobile_number:
                profile.mobile_number = mobile_number
                profile.save()
            
            login(request, user)
            
            if next_url:
                return redirect(next_url)
            return redirect('index')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/signup.html', {'form': form, 'next': next_url})

import time

def login_view(request):
    next_url = request.GET.get('next')
    
    # Check for brute-force lockout
    if 'lockout_until' in request.session:
        if time.time() < request.session['lockout_until']:
            remaining = int(request.session['lockout_until'] - time.time()) // 60
            return render(request, 'core/login.html', {
                'form': AuthenticationForm(),
                'next': next_url,
                'error_msg': f'Too many failed attempts. Try again in {remaining} minutes.'
            })
        else:
            del request.session['lockout_until']
            request.session['login_attempts'] = 0

    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            # Reset attempts on success
            request.session['login_attempts'] = 0
            if 'lockout_until' in request.session:
                del request.session['lockout_until']
                
            user = form.get_user()
            login(request, user)
            if next_url:
                return redirect(next_url)
            return redirect('index')
        else:
            # Increment failed attempts
            attempts = request.session.get('login_attempts', 0) + 1
            request.session['login_attempts'] = attempts
            if attempts >= 5:
                # Lockout for 5 minutes (300 seconds)
                request.session['lockout_until'] = time.time() + 300
                return render(request, 'core/login.html', {
                    'form': AuthenticationForm(),
                    'next': next_url,
                    'error_msg': 'Too many failed attempts. Try again in 5 minutes.'
                })
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form, 'next': next_url})

@login_required
def manage_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('manage_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)
        
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
        
    return render(request, 'core/manage_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'user_orders': user_orders
    })

@login_required
def add_review(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    if request.method == 'POST':
        form = ProductReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()
    return redirect('product_detail', slug=slug)

def about_us(request):
    return render(request, 'core/about_us.html')

from django.contrib import messages

def contact_us(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        Enquiry.objects.create(name=name, email=email, subject=subject, message=message)
        messages.success(request, 'Your enquiry has been submitted successfully.')
        return redirect('contact_us')
    return render(request, 'core/contact_us.html')

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('index')
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .cart import Cart

import json

@require_POST
def add_to_cart(request, variant_id):
    cart = Cart(request)
    variant = get_object_or_404(ProductVariant, id=variant_id)
    
    quantity = 1
    try:
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
    except (json.JSONDecodeError, ValueError):
        pass
        
    # VA Fix: Prevent negative/zero or massive quantities
    if quantity < 1 or quantity > 100:
        return JsonResponse({'status': 'error', 'message': 'Invalid quantity'}, status=400)
        
    cart.add(variant=variant, quantity=quantity)
    
    return JsonResponse({
        'status': 'success',
        'total_items': len(cart),
        'total_price': cart.get_total_price(),
        'variant_id': variant.id,
    })

@require_POST
def remove_from_cart(request, variant_id):
    cart = Cart(request)
    variant = get_object_or_404(ProductVariant, id=variant_id)
    cart.remove(variant=variant)
    
    return JsonResponse({
        'status': 'success',
        'total_items': len(cart),
        'total_price': cart.get_total_price(),
        'variant_id': variant.id,
    })

@require_POST
def decrement_from_cart(request, variant_id):
    cart = Cart(request)
    variant = get_object_or_404(ProductVariant, id=variant_id)
    # If quantity > 1, decrement. Else remove.
    variant_id_str = str(variant.id)
    if variant_id_str in cart.cart:
        if cart.cart[variant_id_str]['quantity'] > 1:
            cart.cart[variant_id_str]['quantity'] -= 1
            cart.save()
        else:
            cart.remove(variant=variant)
            
    return JsonResponse({
        'status': 'success',
        'total_items': len(cart),
        'total_price': cart.get_total_price(),
        'variant_id': variant.id,
        'new_quantity': cart.cart.get(variant_id_str, {}).get('quantity', 0) if variant_id_str in cart.cart else 0
    })

def search_suggestions(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse({'results': []})
    
    # Simple case-insensitive search on product names
    products = Product.objects.filter(is_active=True, name__icontains=query)[:5]
    results = []
    for p in products:
        results.append({
            'name': p.name,
            'slug': p.slug,
            'url': f"/product/{p.slug}/",
            'price': str(p.variants.first().price) if p.variants.exists() else "0",
            'image': p.image.url if p.image else "/static/img/product-placeholder.jpg"
        })
    return JsonResponse({'results': results})

def get_cart_data(request):
    cart = Cart(request)
    return JsonResponse({
        'total_items': len(cart),
        'total_price': cart.get_total_price(),
    })

def cart_view(request):
    cart = Cart(request)
    return render(request, 'core/cart.html', {'cart': cart})

from django.contrib.auth.decorators import login_required
from .forms import OrderForm, PaymentForm
from .models import OrderItem, Payment

@login_required(login_url='/login/')
def checkout_view(request):
    cart = Cart(request)
    if len(cart) == 0 or cart.get_total_price() <= 0:
        return redirect('index')

    if request.method == 'POST':
        order_form = OrderForm(request.POST)
        payment_form = PaymentForm(request.POST)
        
        if order_form.is_valid() and payment_form.is_valid():
            # Create Order
            order = order_form.save(commit=False)
            order.user = request.user
            order.total_amount = cart.get_total_price()
            order.save()
            
            # Create Order Items
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    variant=item['variant'],
                    price=item['price'],
                    quantity=item['quantity']
                )
                
            # Create Payment
            payment = payment_form.save(commit=False)
            payment.order = order
            payment.amount = order.total_amount
            payment.status = 'Pending'
            payment.save()
            
            # Clear Cart
            cart.clear()
            
            return redirect('order_success')
    else:
        # Pre-fill phone if available
        initial_order_data = {}
        try:
            if request.user.profile.mobile_number:
                initial_order_data['phone'] = request.user.profile.mobile_number
            if request.user.profile.address:
                initial_order_data['address'] = request.user.profile.address
        except UserProfile.DoesNotExist:
            pass

        order_form = OrderForm(initial=initial_order_data)
        payment_form = PaymentForm()
        
    return render(request, 'core/checkout.html', {
        'cart': cart,
        'order_form': order_form,
        'payment_form': payment_form
    })

@login_required(login_url='/login/')
def order_success_view(request):
    return render(request, 'core/order_success.html')

def categories_tab_view(request):
    products = Product.objects.filter(is_active=True).prefetch_related('variants')
    return render(request, 'core/categories_tab.html', {
        'products': products,
    })

from django.utils import timezone
from datetime import timedelta
from .models import UserLoginHistory

# --- BACKEND DASHBOARD VIEWS ---
from django.contrib.auth.decorators import user_passes_test

def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.is_superuser,
        login_url='/backend/login/'
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def backend_login(request):
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('backend_dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_superuser:
                login(request, user)
                return redirect('backend_dashboard')
            else:
                messages.error(request, "You are not authorized to access the admin panel.")
    else:
        form = AuthenticationForm()
    return render(request, 'backend/login.html', {'form': form})

from django.db.models import Sum

@admin_required
def backend_dashboard(request):
    total_orders = Order.objects.count()
    total_revenue = Order.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_users = User.objects.count()
    
    # Calculate Live Users (active in last 15 mins)
    fifteen_mins_ago = timezone.now() - timedelta(minutes=15)
    live_users_count = User.objects.filter(profile__last_seen__gte=fifteen_mins_ago).count()
    
    recent_orders = Order.objects.order_by('-created_at')[:5]
    recent_enquiries = Enquiry.objects.filter(status='Pending').order_by('-created_at')[:5]
    recent_logins = UserLoginHistory.objects.select_related('user').order_by('-login_time')[:5]
    
    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_users': total_users,
        'live_users_count': live_users_count,
        'recent_orders': recent_orders,
        'recent_enquiries': recent_enquiries,
        'recent_logins': recent_logins,
    }
    return render(request, 'backend/dashboard.html', context)

@admin_required
def backend_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'backend/orders.html', {'orders': orders})

@require_POST
@admin_required
def backend_update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        messages.success(request, f'Order #{order.id} status updated to {new_status}.')
    return redirect('backend_orders')

@admin_required
def backend_customers(request):
    customers = User.objects.all().select_related('profile').order_by('-date_joined')
    return render(request, 'backend/customers.html', {'customers': customers})

@admin_required
def backend_products(request):
    products = Product.objects.all().prefetch_related('category', 'variants').order_by('-created_at')
    return render(request, 'backend/products.html', {'products': products})

from .forms import ProductForm, ProductVariantForm

@admin_required
def backend_product_add(request):
    if request.method == 'POST':
        product_form = ProductForm(request.POST, request.FILES)
        variant_form = ProductVariantForm(request.POST)
        if product_form.is_valid() and variant_form.is_valid():
            product = product_form.save()
            variant = variant_form.save(commit=False)
            variant.product = product
            variant.save()
            messages.success(request, 'Product and variant created successfully.')
            return redirect('backend_products')
    else:
        product_form = ProductForm()
        variant_form = ProductVariantForm()
        
    return render(request, 'backend/product_form.html', {
        'product_form': product_form,
        'variant_form': variant_form,
        'title': 'Add New Product'
    })

@admin_required
def backend_product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    # Get the first variant for simplicity in this basic setup
    variant = product.variants.first()
    
    if request.method == 'POST':
        product_form = ProductForm(request.POST, request.FILES, instance=product)
        variant_form = ProductVariantForm(request.POST, instance=variant)
        if product_form.is_valid() and variant_form.is_valid():
            product_form.save()
            v = variant_form.save(commit=False)
            v.product = product
            v.save()
            messages.success(request, 'Product updated successfully.')
            return redirect('backend_products')
    else:
        product_form = ProductForm(instance=product)
        variant_form = ProductVariantForm(instance=variant)
        
    return render(request, 'backend/product_form.html', {
        'product_form': product_form,
        'variant_form': variant_form,
        'title': 'Edit Product',
        'product': product
    })

@require_POST
@admin_required
def backend_product_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.is_active = not product.is_active
    product.save()
    status = "Available" if product.is_active else "Out of Stock / Hidden"
    messages.success(request, f'Product "{product.name}" status changed to {status}.')
    return redirect('backend_products')

@admin_required
def backend_enquiries(request):
    enquiries = Enquiry.objects.all().order_by('-created_at')
    if request.method == 'POST':
        enquiry_id = request.POST.get('enquiry_id')
        new_status = request.POST.get('status')
        if enquiry_id and new_status in dict(Enquiry.STATUS_CHOICES):
            enquiry = get_object_or_404(Enquiry, id=enquiry_id)
            enquiry.status = new_status
            enquiry.save()
            messages.success(request, 'Enquiry status updated.')
            return redirect('backend_enquiries')
    return render(request, 'backend/enquiries.html', {'enquiries': enquiries})

