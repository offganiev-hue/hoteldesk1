from django.urls import path

from . import views

urlpatterns = [
    path('book/<slug:slug>/', views.BookingCreateView.as_view(), name='booking-create'),
    path('my-bookings/', views.MyBookingsView.as_view(), name='my-bookings'),
    path('booking/<str:code>/', views.BookingDetailView.as_view(), name='booking-detail'),
    path('booking-status/<str:code>/', views.booking_status, name='booking-status'),
]
