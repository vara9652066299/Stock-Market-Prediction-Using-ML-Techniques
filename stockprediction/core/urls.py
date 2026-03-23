from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('predict/', views.predict, name='predict'),
     path('register/', views.register_user, name='register_user'),  # Registration
    path('login/', views.login_user, name='login_user'),  # User login
    path('logout/', views.logout_user, name='logout_user'),  # User logout
    path('predictions_history/', views.predictions_history, name='predictions_history'),
    path('profile/', views.profile, name='profile'),
    path('change-password/', views.CustomPasswordChangeView.as_view(), name='change_password'),
    path('password-change-done/', views.password_change_done, name='password_change_done'),
   
]
