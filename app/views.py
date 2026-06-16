from django.shortcuts import render
from django.contrib.auth.forms import UserCreationForm
from .forms import UserSignupForm
from django.shortcuts import render, redirect
from .models import ShoppingItemsincart, AccountUser
from django.contrib.auth.hashers import check_password
from .forms import UserLoginForm
from .forms import UserSignupForm
from .models import ShoppingItem
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout

def index(request):
    user_id = request.session.get("user_id")

    user = None
    if user_id:
        user = AccountUser.objects.filter(user_id=user_id).first()

    return render(request, "app/main.html", {"user": user})

def admin_register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        print(":D", form)
        if form.is_valid():
            user = form.save()
            user.is_staff = True
            user.save()
            print("save:", user)

            return redirect("admin_login")
    else:
        print(form.errors)
        form = UserCreationForm()

    return render(request, "app/accounts/admin_register.html", {"form": form})

def admin_login(request):
    if request.method == "POST":
        user_id = request.POST.get("user_id")
        password = request.POST.get("password")

        user = authenticate(request, username=user_id, password=password)
        print(user)

        if user is not None:            
            if user.is_staff:
                login(request, user)
                return redirect("admin_page")

    return render(request, "app/accounts/admin_login.html")

@login_required
def admin_page(request):
    if not request.user.is_staff:
        return redirect("index")

    return render(request, "app/accounts/admin_page.html")

def admin_logout(request):
    logout(request)
    return redirect("admin_login")

def user_register(request):
    if request.method == "POST":
        form = UserSignupForm(request.POST)
        if form.is_valid():
            return render(
                request,
                "app/accounts/user_confirm.html",
                {"data": form.cleaned_data}
            )
    else:
        form = UserSignupForm()

    return render(request, "app/accounts/user_register.html", {"form": form})

def user_register_commit(request):
    if request.method == "POST":
        AccountUser.objects.create(
            user_id=request.POST.get("user_id"),
            password=request.POST.get("password"),
            name=request.POST.get("name"),
            address=request.POST.get("address"),
        )

        #print("いま入ってるデータベースだよん", AccountUser.objects.all())

        return render(
            request,
            "app/accounts/user_register_commit.html",
            {"name": request.POST.get("name")}
        )

def user_login(request):
    form = UserLoginForm(request.POST)
    if request.method == "POST":
        user_id = request.POST.get("user_id")
        password = request.POST.get("password")

        user = AccountUser.objects.filter(user_id=user_id).first()

        #print("全部だよん", AccountUser.objects.all())

        if user:
            if user_id == user.user_id and password == user.password:
                request.session["user_id"] = user.user_id
                #print(":D")
                return redirect("index")

        return render(
            request,
            "app/accounts/user_login.html",
            {"form": form}
        )

    return render(request, "app/accounts/user_login.html", {"form": form})

def user_info(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("user_login")
    
    user = AccountUser.objects.filter(user_id=user_id).first()
    #print(user)

    return render(request, "app/accounts/user_info.html", {"user": user})

def user_update(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("user_login")

    user = AccountUser.objects.filter(user_id=user_id).first()

    if request.method == "POST":
        form = UserSignupForm(request.POST, initial={"user_id": user.user_id})
        form.fields["user_id"].disabled = True
        if form.is_valid():
            return render(
                request,
                "app/accounts/user_update_confirm.html",
                {"data": form.cleaned_data}
            )
    else:
        form = UserSignupForm(initial={
            "user_id": user.user_id,
            "password": user.password,
            "password_confirm": user.password,
            "name": user.name,
            "address": user.address,
        })
        form.fields["user_id"].disabled = True

    return render(request, "app/accounts/user_update.html", {
        "form": form
    })

def user_update_commit(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("user_login")

    user = AccountUser.objects.filter(user_id=user_id).first()

    if request.method == "POST" and user:
        user.password = request.POST.get("password")
        user.name = request.POST.get("name")
        user.address = request.POST.get("address")
        user.save()

    return render(
        request,
        "app/accounts/user_update_commit.html",
        {"data": user}
    )

def withdraw_confirm(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("user_login")

    user = AccountUser.objects.filter(user_id=user_id).first()

    return render(
        request,
        "app/accounts/withdraw_confirm.html",
        {"name": user.name}
    )

def withdraw_commit(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("user_login")

    user = AccountUser.objects.filter(user_id=user_id).first()

    if request.method == "POST" and user:
        user.delete()                  
        request.session.flush()

    return render(request, "app/accounts/withdraw_commit.html", {"name": user.name})

def serch_result(request):
    category = request.GET.get("category")
    keyword = request.GET.get("keyword")

    items = ShoppingItem.objects.all()

    if category:
        items = items.filter(category__name=category)

    if keyword:
        items = items.filter(name__icontains=keyword)

    for item in items:
        print(item.category)

    return render(
        request,
        "shop/serch_result.html",
        {
            "items": items,
            "category": category,
            "keyword": keyword,
        }
    )

def user_logout(request):
    request.session.flush()
    return redirect("user_login")
    

def item_detail(request, item_id):
    item = get_object_or_404(ShoppingItem, item_id=item_id)

    return render(request, "shop/item_detail.html", {
        "item": item
    })

def cart(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("user_login")

    user = AccountUser.objects.get(user_id=user_id)

    if request.method == "POST":
        action = request.POST.get("action")

        if action:
            cart_id = request.POST.get("cart_id")
            cart_item = ShoppingItemsincart.objects.get(id=cart_id)

            if action == "increase":
                if cart_item.amount < cart_item.item.stock:
                    cart_item.amount += 1

            elif action == "decrease":
                cart_item.amount -= 1

            if cart_item.amount <= 0:
                cart_item.delete()
            else:
                cart_item.save()

            return redirect("cart")

        else:
            amount = int(request.POST.get("amount"))
            item_id = request.POST.get("item_id")

            item = ShoppingItem.objects.get(item_id=item_id)

            if amount > item.stock:
                return HttpResponse("在庫を超えています")

            ShoppingItemsincart.objects.create(
                amount=amount,
                item=item,
                user=user
            )

            return redirect("cart")


    cart_items = ShoppingItemsincart.objects.filter(user=user)

    for c in cart_items:
        c.subtotal = c.item.price * c.amount

    total = 0
    for c in cart_items:
        total += c.subtotal

    return render(request, "shop/cart.html", {
        "cart_items": cart_items,
        "total": total,
    })