from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from admin_panel.models import Prediction, FavoriteStock
from .forms import UserRegisterForm
from .forms import PredictForm
from .utils.model import train_and_forecast, ModelError
import yfinance as yf
from datetime import datetime, timedelta
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy

# User Registration
def register_user(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful. You can now log in.')
            return redirect('login_user')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})

# User Login
def login_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'login.html')

# User Logout
def logout_user(request):
    logout(request)
    return redirect('login_user')

@login_required(login_url='/login/')
def predictions_history(request):
    predictions = Prediction.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "predictions.html", {"predictions": predictions})


def index(request):
    form = PredictForm()
    return render(request, 'index.html', {'form': form})

def predict(request):
    if request.method != 'POST':
        return redirect('index')

    form = PredictForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Please correct the errors below.')
        return render(request, 'index.html', {'form': form})

    stock_obj = form.cleaned_data['ticker']
    ticker = stock_obj.ticker.upper() 
    horizon = form.cleaned_data['horizon']
    period = form.cleaned_data['period']

    try:
        result = train_and_forecast(ticker=ticker, horizon=horizon, period=period)

        if "warning" in result:
            messages.error(request, result["warning"])
            return redirect('index')

        forecast_list = result["forecast"]  # this is a list of dicts
        mae = result["metrics"]["mae"]
        rmse = result["metrics"]["rmse"]
        plot_base64 = result["plot_base64"]

        # ✅ get the last prediction
        last_row = forecast_list[-1]
        predicted_date = last_row["date"]
        predicted_price = last_row["prediction"]

        # Save prediction in DB if logged in
        if request.user.is_authenticated:
            Prediction.objects.create(
                user=request.user,
                stock=stock_obj,
                horizon=horizon,
                period=period,
                predicted_price=predicted_price,
                predicted_date=predicted_date
            )

    except Exception as e:
        messages.error(request, f'Unexpected error: {e}')
        return redirect('index')

    ctx = {
        'ticker': ticker,
        'horizon': horizon,
        'mae': mae,
        'rmse': rmse,
        'forecast': forecast_list,   # list of dicts, pass directly to template
        'plot_base64': plot_base64,
    }
    return render(request, 'results.html', ctx)




@login_required(login_url='/login/')
def profile(request):
    # Detect if the user is staff/admin
    if request.user.is_staff:
        return render(request, "admin_panel/profile.html", {"user": request.user})
    else:
        return render(request, "profile.html", {"user": request.user})

class CustomPasswordChangeView(PasswordChangeView):
    success_url = reverse_lazy('password_change_done')

    def get_template_names(self):
        if self.request.user.is_staff:  
            return ["admin_panel/change_password.html"]  # Admin template
        return ["change_password.html"]  # User template


@login_required(login_url='/login/')
def password_change_done(request):
    if request.user.is_staff:
        return render(request, "admin_panel/password_change_done.html")
    return render(request, "password_change_done.html")
