from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from .models import Stock, Prediction, Log
from .forms import StockForm
import csv
from django.contrib.auth.models import User
from django.db.models import Count

# Admin Login
def login_admin(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:  # Only staff can login
            login(request, user)
            return redirect('admin_dashboard')
    return render(request, 'admin_panel/login.html')

# Admin Logout
def logout_admin(request):
    logout(request)
    return redirect('login_admin')

# Dashboard
@login_required(login_url='/login/')
def dashboard(request):
    total_stocks = Stock.objects.count()
    total_predictions = Prediction.objects.count()
    total_users = User.objects.count()

    most_predicted = (
        Prediction.objects.values('stock__ticker')
        .annotate(count=Count('stock'))
        .order_by('-count')[:5]
    )

    context = {
        'total_stocks': total_stocks,
        'total_predictions': total_predictions,
        'total_users': total_users,
        'most_predicted': most_predicted,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@login_required(login_url='/login/')
def manage_stocks(request):
    stock_list = Stock.objects.all().order_by("id")
    paginator = Paginator(stock_list, 10)  # 10 per page
    page_number = request.GET.get("page")
    stocks = paginator.get_page(page_number)
    return render(request, "admin_panel/stocks.html", {"stocks": stocks})

@login_required(login_url='/login/')
def add_stock(request):
    if request.method == 'POST':
        form = StockForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_stocks')
    else:
        form = StockForm()
    return render(request, 'admin_panel/add_stock.html', {'form': form})

@login_required(login_url='/login/')
def delete_stock(request, stock_id):
    stock = get_object_or_404(Stock, id=stock_id)
    
    if request.method == "POST":
        stock.delete()
        messages.success(request, f"Stock '{stock.ticker}' deleted successfully!")
        return redirect("manage_stocks")
    
    # Optional: confirmation page (if you don't want JS confirm)
    return render(request, "admin_panel/delete_stock_confirm.html", {"stock": stock})

@login_required(login_url='/login/')
def edit_stock(request, id):
    stock = get_object_or_404(Stock, id=id)
    if request.method == 'POST':
        form = StockForm(request.POST, instance=stock)
        if form.is_valid():
            form.save()
            return redirect('manage_stocks')
    else:
        form = StockForm(instance=stock)
    return render(request, 'admin_panel/edit_stock.html', {'form': form})

# Manage Predictions
@login_required(login_url='/login/')
def manage_predictions(request):
    predictions = Prediction.objects.all()
    return render(request, 'admin_panel/predictions.html', {'predictions': predictions})

# View Logs
@login_required(login_url='/login/')
def view_logs(request):
    logs = Log.objects.all()
    return render(request, 'admin_panel/logs.html', {'logs': logs})

# Export CSV
@login_required(login_url='/login/')
def export_predictions_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="predictions.csv"'
    writer = csv.writer(response)
    writer.writerow(['User', 'Stock', 'Predicted Price', 'Date'])

    # If admin/staff → export all
    if request.user.is_staff:
        predictions = Prediction.objects.all()
    else:
        # If normal user → only their predictions
        predictions = Prediction.objects.filter(user=request.user)

    for p in predictions:
        writer.writerow([
            p.user.username,
            p.stock.ticker,
            p.predicted_price,
            p.predicted_date.strftime("%Y-%m-%d %H:%M")
        ])

    return response

@login_required(login_url='/login/')
def user_list(request):
    users = User.objects.all()
    return render(request, "admin_panel/user_list.html", {"users": users})


@login_required(login_url='/login/')
# ✅ User Views
def view_users(request):
    users = User.objects.all()
    return render(request, "admin_panel/view_users.html", {"users": users})

@login_required(login_url='/login/')
def manage_users(request):
    users_list = User.objects.all().order_by('-date_joined')
    paginator = Paginator(users_list, 5)  # 5 users per page

    page_number = request.GET.get("page")
    users = paginator.get_page(page_number)

    return render(request, "admin_panel/manage_users.html", {"users": users})


@login_required(login_url='/login/')
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        user.delete()
        messages.success(request, "User deleted successfully.")
        return redirect("manage_users")
    return render(request, "admin_panel/confirm_delete.html", {"user": user})


@login_required(login_url='/login/')
def view_user_predictions(request, user_id):
    user = get_object_or_404(User, id=user_id)
    predictions = Prediction.objects.filter(user=user).order_by('-created_at')
    return render(request, "admin_panel/view_user_predictions.html", {
        "user": user,
        "predictions": predictions
    })

@login_required(login_url='/login/')
def prediction_list(request):
    predictions = Prediction.objects.select_related("stock", "user").order_by("-created_at")
    return render(request, "admin_panel/prediction_list.html", {"predictions": predictions})


# ✅ Prediction Views
@login_required(login_url='/login/')
def view_predictions(request):
    predictions = Prediction.objects.all()
    return render(request, "admin_panel/view_predictions.html", {"predictions": predictions})

@login_required(login_url='/login/')
def manage_predictions_list(request):
    predictions = Prediction.objects.all()
    return render(request, "admin_panel/manage_predictions.html", {"predictions": predictions})