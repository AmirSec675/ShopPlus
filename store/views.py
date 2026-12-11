from decimal import Decimal
import re
import secrets

from django.contrib.auth import (
    authenticate,
    get_user_model,
    login as auth_login,
    logout as auth_logout,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Product, Category, Order, OrderItem, Address


User = get_user_model()


# -------------------------
# General Helpers
# -------------------------

def normalize_phone(phone):
    phone = str(phone).translate(
        str.maketrans(
            '۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩',
            '01234567890123456789'
        )
    )
    return re.sub(r'\D', '', phone)


def is_ajax_request(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def set_cart_notice(request, message):
    request.session['cart_notice'] = message
    request.session.modified = True


def take_cart_notice(request):
    return request.session.pop('cart_notice', None)


def get_cart_count(request):
    cart_items = request.session.get('cart', {})
    return sum(int(quantity) for quantity in cart_items.values())


def generate_order_tracking_code():
    while True:
        code = f"SP-{secrets.randbelow(90000000) + 10000000}"

        if not Order.objects.filter(tracking_code=code).exists():
            return code


def get_safe_next_url(request):
    next_url = (
        request.POST.get('next')
        or request.GET.get('next')
    )

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return next_url

    return None


# -------------------------
# Home and Store
# -------------------------

def home(request):
    return render(request, 'store/home.html')


def store(request):
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()

    search_query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()

    if search_query:
        products = products.filter(name__icontains=search_query)

    if category_id:
        products = products.filter(category_id=category_id)

    notice = take_cart_notice(request)
    favorite_ids = request.session.get('favorites', [])

    return render(request, 'store/store.html', {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'cart_notice': notice,
        'favorite_ids': favorite_ids,
        'cart_count': get_cart_count(request),
    })


# -------------------------
# User Registration
# -------------------------

def register(request):
    next_url = get_safe_next_url(request)

    if request.user.is_authenticated:
        return redirect(next_url or 'account')

    error = None

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone = normalize_phone(request.POST.get('phone', ''))
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not first_name or not last_name or not phone:
            error = 'تمام فیلدها الزامی هستند.'

        elif not (10 <= len(phone) <= 15):
            error = 'شماره موبایل معتبر وارد کنید.'

        elif User.objects.filter(username=phone).exists():
            error = (
                'این شماره موبایل قبلاً ثبت شده است. '
                'لطفاً وارد حساب خود شوید.'
            )

        elif password != confirm_password:
            error = 'رمز عبور و تکرار آن یکسان نیستند.'

        else:
            new_user = User(
                username=phone,
                first_name=first_name,
                last_name=last_name,
            )

            try:
                validate_password(password, user=new_user)
            except ValidationError as validation_error:
                error = ' '.join(validation_error.messages)

            if error is None:
                new_user.set_password(password)
                new_user.save()

                # ورود، اطلاعات سبد خرید مهمان را حفظ می‌کند.
                auth_login(request, new_user)

                return redirect(next_url or 'account')

    return render(request, 'store/register.html', {
        'error': error,
        'next': next_url or '',
    })


# -------------------------
# User Login
# -------------------------

def user_login(request):
    next_url = get_safe_next_url(request)

    if request.user.is_authenticated:
        return redirect(next_url or 'account')

    error = None

    if request.method == 'POST':
        phone = normalize_phone(request.POST.get('phone', ''))
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=phone,
            password=password
        )

        if user is not None:
            # ورود، سبد خرید ذخیره‌شده در session را حفظ می‌کند.
            auth_login(request, user)

            return redirect(next_url or 'account')

        error = 'شماره موبایل یا رمز عبور اشتباه است.'

    return render(request, 'store/login.html', {
        'error': error,
        'next': next_url or '',
    })


# -------------------------
# User Logout
# -------------------------

@require_POST
def user_logout(request):
    auth_logout(request)
    return redirect('home')


# -------------------------
# My Account
# -------------------------

@login_required(login_url='login')
def account(request):
    error = None
    success = None

    if request.method == 'POST':
        field = request.POST.get('field', '').strip()

        # ویرایش نام فقط نام را تغییر می‌دهد.
        if field == 'first_name':
            first_name = request.POST.get('first_name', '').strip()

            if not first_name:
                error = 'نام نمی‌تواند خالی باشد.'
            else:
                request.user.first_name = first_name
                request.user.save(update_fields=['first_name'])
                success = 'نام شما با موفقیت تغییر کرد.'

        # ویرایش نام خانوادگی فقط همان فیلد را تغییر می‌دهد.
        elif field == 'last_name':
            last_name = request.POST.get('last_name', '').strip()

            if not last_name:
                error = 'نام خانوادگی نمی‌تواند خالی باشد.'
            else:
                request.user.last_name = last_name
                request.user.save(update_fields=['last_name'])
                success = 'نام خانوادگی شما با موفقیت تغییر کرد.'

        # تغییر شماره موبایل با بررسی رمز فعلی.
        elif field == 'phone':
            phone = normalize_phone(request.POST.get('phone', ''))
            current_password = request.POST.get(
                'current_password',
                ''
            )

            if not (10 <= len(phone) <= 15):
                error = 'شماره موبایل معتبر وارد کنید.'

            elif User.objects.filter(username=phone).exclude(
                pk=request.user.pk
            ).exists():
                error = (
                    'این شماره موبایل قبلاً توسط کاربر دیگری '
                    'ثبت شده است.'
                )

            elif not current_password:
                error = 'برای تغییر شماره، رمز عبور فعلی را وارد کنید.'

            else:
                authenticated_user = authenticate(
                    request,
                    username=request.user.username,
                    password=current_password
                )

                if authenticated_user is None:
                    error = 'رمز عبور فعلی اشتباه است.'

                else:
                    request.user.username = phone
                    request.user.save(update_fields=['username'])
                    success = 'شماره موبایل شما با موفقیت تغییر کرد.'

        else:
            error = 'درخواست ویرایش معتبر نیست.'

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    total_spent = sum(
        (order.total_price for order in orders),
        Decimal('0.00')
    )

    return render(request, 'store/account.html', {
        'orders': orders,
        'total_spent': total_spent,
        'error': error,
        'success': success,
    })


# -------------------------
# My Addresses
# -------------------------

@login_required(login_url='login')
def add_address(request):
    error = None
    return_to_checkout = (
        request.GET.get('next') == 'checkout'
    )

    if request.method == 'POST':
        return_to_checkout = (
            request.POST.get('next') == 'checkout'
        )

        title = request.POST.get('title', '').strip()
        province = request.POST.get('province', '').strip()
        city = request.POST.get('city', '').strip()
        district = request.POST.get('district', '').strip()
        street_address = request.POST.get(
            'street_address', ''
        ).strip()
        plaque = request.POST.get('plaque', '').strip()
        unit = request.POST.get('unit', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()

        if not all([
            title,
            province,
            city,
            street_address,
            postal_code,
        ]):
            error = 'لطفاً تمام فیلدهای ضروری را تکمیل کنید.'

        else:
            with transaction.atomic():
                has_address = Address.objects.filter(
                    user=request.user
                ).exists()

                make_default = (
                    request.POST.get('is_default') == 'on'
                    or not has_address
                )

                if make_default:
                    Address.objects.filter(
                        user=request.user
                    ).update(is_default=False)

                Address.objects.create(
                    user=request.user,
                    title=title,
                    province=province,
                    city=city,
                    district=district,
                    street_address=street_address,
                    plaque=plaque,
                    unit=unit,
                    postal_code=postal_code,
                    is_default=make_default,
                )

            if return_to_checkout:
                return redirect('checkout')

            return redirect('addresses')

    return render(request, 'store/address_form.html', {
        'error': error,
        'page_title': 'افزودن آدرس جدید',
        'address': None,
        'next': 'checkout' if return_to_checkout else '',
    })


@login_required(login_url='login')
def addresses(request):
    user_addresses = Address.objects.filter(
        user=request.user
    )

    return render(request, 'store/addresses.html', {
        'addresses': user_addresses,
    })


@login_required(login_url='login')
def edit_address(request, address_id):
    address = get_object_or_404(
        Address,
        id=address_id,
        user=request.user
    )

    error = None

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        province = request.POST.get('province', '').strip()
        city = request.POST.get('city', '').strip()
        district = request.POST.get('district', '').strip()
        street_address = request.POST.get(
            'street_address', ''
        ).strip()
        plaque = request.POST.get('plaque', '').strip()
        unit = request.POST.get('unit', '').strip()
        postal_code = request.POST.get('postal_code', '').strip()

        if not all([
            title,
            province,
            city,
            street_address,
            postal_code,
        ]):
            error = 'لطفاً تمام فیلدهای ضروری را تکمیل کنید.'

        else:
            with transaction.atomic():
                make_default = (
                    request.POST.get('is_default') == 'on'
                )

                if make_default:
                    Address.objects.filter(
                        user=request.user
                    ).exclude(pk=address.pk).update(
                        is_default=False
                    )

                address.title = title
                address.province = province
                address.city = city
                address.district = district
                address.street_address = street_address
                address.plaque = plaque
                address.unit = unit
                address.postal_code = postal_code

                if make_default:
                    address.is_default = True

                address.save()

            return redirect('addresses')

    return render(request, 'store/address_form.html', {
        'error': error,
        'page_title': 'ویرایش آدرس',
        'address': address,
        'next': '',
    })


@login_required(login_url='login')
@require_POST
def delete_address(request, address_id):
    address = get_object_or_404(
        Address,
        id=address_id,
        user=request.user
    )

    was_default = address.is_default
    address.delete()

    if was_default:
        next_address = Address.objects.filter(
            user=request.user
        ).first()

        if next_address:
            next_address.is_default = True
            next_address.save(update_fields=['is_default'])

    return redirect('addresses')


@login_required(login_url='login')
@require_POST
def set_default_address(request, address_id):
    address = get_object_or_404(
        Address,
        id=address_id,
        user=request.user
    )

    with transaction.atomic():
        Address.objects.filter(
            user=request.user
        ).update(is_default=False)

        address.is_default = True
        address.save(update_fields=['is_default'])

    return redirect('addresses')


# -------------------------
# Favorites
# -------------------------

def favorites(request):
    favorite_ids = request.session.get('favorites', [])

    products = Product.objects.filter(
        id__in=favorite_ids
    )

    return render(request, 'store/favorites.html', {
        'products': products,
    })


@require_POST
def add_favorite(request, product_id):
    get_object_or_404(Product, id=product_id)

    favorite_ids = request.session.get('favorites', [])
    product_key = str(product_id)

    # برای سازگاری با شناسه‌های عددی قدیمی session
    favorite_ids = [str(item) for item in favorite_ids]

    if product_key in favorite_ids:
        favorite_ids.remove(product_key)
        is_favorite = False
        message = 'محصول از علاقه‌مندی‌ها حذف شد.'
    else:
        favorite_ids.append(product_key)
        is_favorite = True
        message = 'محصول به علاقه‌مندی‌ها اضافه شد.'

    request.session['favorites'] = favorite_ids
    request.session.modified = True

    if is_ajax_request(request):
        return JsonResponse({
            'success': True,
            'is_favorite': is_favorite,
            'message': message,
        })

    return redirect('store')


@login_required(login_url='login')
@require_POST
def remove_favorite(request, product_id):
    favorite_ids = request.session.get('favorites', [])
    product_key = str(product_id)

    favorite_ids = [str(item) for item in favorite_ids]

    if product_key in favorite_ids:
        favorite_ids.remove(product_key)

    request.session['favorites'] = favorite_ids
    request.session.modified = True

    return redirect('favorites')


# -------------------------
# Shopping Cart
# -------------------------

@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart_items = request.session.get('cart', {})
    product_key = str(product.id)
    current_quantity = int(cart_items.get(product_key, 0))

    if not product.is_available or product.stock <= 0:
        message = 'این محصول در حال حاضر موجود نیست.'

        if is_ajax_request(request):
            return JsonResponse({
                'success': False,
                'message': message,
            }, status=400)

        set_cart_notice(request, message)
        return redirect('store')

    if current_quantity >= product.stock:
        message = (
            f'موجودی انبار کافی نیست. '
            f'حداکثر موجودی این محصول {product.stock} عدد است.'
        )

        if is_ajax_request(request):
            return JsonResponse({
                'success': False,
                'message': message,
            }, status=400)

        set_cart_notice(request, message)
        return redirect('store')

    cart_items[product_key] = current_quantity + 1
    request.session['cart'] = cart_items
    request.session.modified = True

    message = 'محصول با موفقیت به سبد خرید اضافه شد.'

    if is_ajax_request(request):
        return JsonResponse({
            'success': True,
            'message': message,
            'cart_count': get_cart_count(request),
        })

    set_cart_notice(request, message)
    return redirect('store')


def cart(request):
    cart_items = request.session.get('cart', {})
    products = Product.objects.filter(
        id__in=cart_items.keys()
    )

    items = []
    total_price = Decimal('0.00')

    for product in products:
        quantity = int(cart_items.get(str(product.id), 0))

        if quantity <= 0:
            continue

        subtotal = product.price * quantity

        items.append({
            'product': product,
            'product_id': product.pk,
            'quantity': quantity,
            'subtotal': subtotal,
            'available_stock': product.stock,
        })

        total_price += subtotal

    notice = take_cart_notice(request)

    return render(request, 'store/cart.html', {
        'items': items,
        'total_price': total_price,
        'cart_notice': notice,
        'cart_count': get_cart_count(request),
    })


@require_POST
def increase_cart(request, product_id):
    cart_items = request.session.get('cart', {})
    product_key = str(product_id)

    if product_key not in cart_items:
        return redirect('cart')

    product = get_object_or_404(Product, id=product_id)
    current_quantity = int(cart_items[product_key])

    if not product.is_available or product.stock <= 0:
        set_cart_notice(
            request,
            'این محصول در حال حاضر موجود نیست.'
        )
        return redirect('cart')

    if current_quantity >= product.stock:
        set_cart_notice(
            request,
            f'موجودی انبار کافی نیست. حداکثر موجودی '
            f'{product.stock} عدد است.'
        )
        return redirect('cart')

    cart_items[product_key] = current_quantity + 1
    request.session['cart'] = cart_items
    request.session.modified = True

    return redirect('cart')


@require_POST
def decrease_cart(request, product_id):
    cart_items = request.session.get('cart', {})
    product_key = str(product_id)

    if product_key in cart_items:
        cart_items[product_key] = int(cart_items[product_key]) - 1

        if cart_items[product_key] <= 0:
            del cart_items[product_key]

    request.session['cart'] = cart_items
    request.session.modified = True

    return redirect('cart')


@require_POST
def remove_cart(request, product_id):
    cart_items = request.session.get('cart', {})
    product_key = str(product_id)

    cart_items.pop(product_key, None)

    request.session['cart'] = cart_items
    request.session.modified = True

    return redirect('cart')


# -------------------------
# Checkout and Orders
# -------------------------

@login_required(login_url='login')
def checkout(request):
    cart_items = request.session.get('cart', {})

    if not cart_items:
        return redirect('cart')

    products = Product.objects.filter(
        id__in=cart_items.keys()
    )

    product_map = {
        str(product.id): product
        for product in products
    }

    items = []
    total_price = Decimal('0.00')
    error = None

    for product_id, quantity in cart_items.items():
        quantity = int(quantity)
        product = product_map.get(str(product_id))

        if product is None:
            error = (
                'یکی از محصولات سبد خرید دیگر در فروشگاه موجود نیست.'
            )
            break

        if (
            quantity <= 0
            or not product.is_available
            or product.stock < quantity
        ):
            error = (
                f'موجودی محصول «{product.name}» کافی نیست. '
                f'تعداد موجود در انبار: {product.stock} عدد.'
            )
            break

        subtotal = product.price * quantity

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

        total_price += subtotal

    if error:
        set_cart_notice(request, error)
        return redirect('cart')

    user_addresses = Address.objects.filter(
        user=request.user
    )

    default_address = user_addresses.filter(
        is_default=True
    ).first()

    if request.method == 'POST':
        address_id = request.POST.get('address_id', '')

        selected_address = Address.objects.filter(
            user=request.user,
            id=address_id
        ).first()

        if not selected_address:
            error = (
                'لطفاً یکی از آدرس‌های ذخیره‌شده خود را انتخاب کنید.'
            )

        elif (
            not request.user.first_name
            or not request.user.last_name
        ):
            error = (
                'ابتدا نام و نام خانوادگی خود را در حساب کاربری '
                'تکمیل کنید.'
            )

        elif not normalize_phone(request.user.username):
            error = 'شماره موبایل حساب کاربری معتبر نیست.'

        else:
            customer_name = (
                f'{request.user.first_name} '
                f'{request.user.last_name}'
            ).strip()

            phone = normalize_phone(request.user.username)

            address_title = selected_address.title
            province = selected_address.province
            city = selected_address.city
            district = selected_address.district

            address_parts = [
                selected_address.street_address,
            ]

            if selected_address.plaque:
                address_parts.append(
                    f'پلاک {selected_address.plaque}'
                )

            if selected_address.unit:
                address_parts.append(
                    f'واحد {selected_address.unit}'
                )

            full_address = '، '.join(address_parts)
            postal_code = selected_address.postal_code
            notes = request.POST.get('notes', '').strip()

        if error is None:
            with transaction.atomic():
                locked_products = (
                    Product.objects.select_for_update()
                    .filter(id__in=cart_items.keys())
                )

                locked_product_map = {
                    str(product.id): product
                    for product in locked_products
                }

                for product_id, quantity in cart_items.items():
                    quantity = int(quantity)
                    product = locked_product_map.get(
                        str(product_id)
                    )

                    if (
                        product is None
                        or not product.is_available
                        or product.stock < quantity
                    ):
                        available = (
                            product.stock if product else 0
                        )
                        name = (
                            product.name
                            if product
                            else 'یکی از محصولات'
                        )

                        error = (
                            f'موجودی «{name}» کافی نیست. '
                            f'تعداد موجود: {available} عدد.'
                        )
                        break

                if error is None:
                    current_total = Decimal('0.00')

                    for product_id, quantity in cart_items.items():
                        product = locked_product_map[
                            str(product_id)
                        ]
                        current_total += (
                            product.price * int(quantity)
                        )

                    order = Order.objects.create(
                        user=request.user,
                        tracking_code=generate_order_tracking_code(),
                        customer_name=customer_name,
                        phone=phone,
                        address_title=address_title,
                        province=province,
                        city=city,
                        district=district,
                        address=full_address,
                        postal_code=postal_code,
                        notes=notes,
                        total_price=current_total,
                    )

                    for product_id, quantity in cart_items.items():
                        quantity = int(quantity)
                        product = locked_product_map[
                            str(product_id)
                        ]

                        subtotal = product.price * quantity

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            product_name=product.name,
                            unit_price=product.price,
                            quantity=quantity,
                            subtotal=subtotal,
                        )

                        product.stock -= quantity
                        product.save(update_fields=['stock'])

                    # فقط پس از ثبت کامل سفارش، سبد خرید پاک می‌شود.
                    request.session['cart'] = {}
                    request.session['last_order_id'] = order.id
                    request.session.modified = True

                    return redirect('order_success')

    return render(request, 'store/checkout.html', {
        'items': items,
        'total_price': total_price,
        'error': error,
        'addresses': user_addresses,
        'default_address': default_address,
        'cart_count': get_cart_count(request),
    })


@login_required(login_url='login')
def order_success(request):
    order_id = request.session.get('last_order_id')

    if not order_id:
        return redirect('store')

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'store/order_success.html', {
        'order': order,
    })
