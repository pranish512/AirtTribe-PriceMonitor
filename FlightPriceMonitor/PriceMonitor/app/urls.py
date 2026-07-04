from django.urls import path

from . import views

urlpatterns = [
    # Public
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),

    # Internal mock price feed (no auth -- called by the Celery task)
    path('flights/price/', views.get_flight_price, name='flight-price'),

    # Protected (JWT)
    path('alerts/', views.AlertListCreateView.as_view(), name='alert-list-create'),
    path('alerts/<int:id>/', views.AlertDeactivateView.as_view(), name='alert-deactivate'),
    path('admin/summary/', views.AdminSummaryView.as_view(), name='admin-summary'),
]
