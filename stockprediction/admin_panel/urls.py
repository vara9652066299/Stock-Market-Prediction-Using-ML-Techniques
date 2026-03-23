from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='admin_dashboard'),
    path('stocks/', views.manage_stocks, name='manage_stocks'),
    path('stocks/add/', views.add_stock, name='add_stock'),
    path('stocks/edit/<int:id>/', views.edit_stock, name='edit_stock'),
    path("stocks/delete/<int:stock_id>/", views.delete_stock, name="delete_stock"),
    path('predictions/', views.manage_predictions, name='manage_predictions'),
    path('logs/', views.view_logs, name='view_logs'),
    path('login/', views.login_admin, name='login_admin'),
    path('logout/', views.logout_admin, name='logout_admin'),
    path('export/csv/', views.export_predictions_csv, name='export_csv'),
    path("users/", views.user_list, name="user_list"),
    path("predictions/", views.prediction_list, name="prediction_list"),
    # Users
    path('users/view/', views.view_users, name='view_users'),
    path('users/manage/', views.manage_users, name='manage_users'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('view-user-predictions/<int:user_id>/', views.view_user_predictions, name='view_user_predictions'),

    # Predictions
    path('predictions/view/', views.view_predictions, name='view_predictions'),
    path('predictionslist/manage/', views.manage_predictions_list, name='manage_predictions_list'),
]
