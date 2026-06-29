from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('categories/', views.categories_tab_view, name='categories_tab'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # Cart URLs
    path('cart/add/<int:variant_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:variant_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/decrement/<int:variant_id>/', views.decrement_from_cart, name='decrement_from_cart'),
    path('cart/data/', views.get_cart_data, name='get_cart_data'),
    path('cart/', views.cart_view, name='cart_view'),
    
    # Search API
    path('search/suggestions/', views.search_suggestions, name='search_suggestions'),
    
    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),
    path('order-success/', views.order_success_view, name='order_success'),
    
    # User Profile & Pages
    path('profile/', views.manage_profile, name='manage_profile'),
    path('about/', views.about_us, name='about_us'),
    path('contact/', views.contact_us, name='contact_us'),
    
    # Reviews
    path('product/<slug:slug>/review/', views.add_review, name='add_review'),

    # Authentication
    
    # Backend Dashboard
    path('backend/login/', views.backend_login, name='backend_login'),
    path('backend/', views.backend_dashboard, name='backend_dashboard'),
    path('backend/orders/', views.backend_orders, name='backend_orders'),
    path('backend/orders/<int:order_id>/update/', views.backend_update_order_status, name='backend_update_order_status'),
    path('backend/products/', views.backend_products, name='backend_products'),
    path('backend/products/add/', views.backend_product_add, name='backend_product_add'),
    path('backend/products/<int:product_id>/edit/', views.backend_product_edit, name='backend_product_edit'),
    path('backend/products/<int:product_id>/toggle/', views.backend_product_toggle, name='backend_product_toggle'),
    path('backend/customers/', views.backend_customers, name='backend_customers'),
    path('backend/enquiries/', views.backend_enquiries, name='backend_enquiries'),
]
