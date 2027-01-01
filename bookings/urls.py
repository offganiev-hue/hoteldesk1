from django.urls import path

from . import views

urlpatterns = [
    path('book/<slug:slug>/', views.BookingCreateView.as_view(), name='booking-create'),
    path('my-bookings/', views.MyBookingsView.as_view(), name='my-bookings'),
    path('booking/<str:code>/', views.BookingDetailView.as_view(), name='booking-detail'),
    path('booking-status/<str:code>/', views.booking_status, name='booking-status'),
    path('reception/', views.ReceptionView.as_view(), name='reception'),
    path('bookings/', views.BookingListView.as_view(), name='booking-list'),
    path('review-create/<slug:slug>/', views.ReviewCreateView.as_view(), name='review-create'),
    path('review-delete/<int:pk>/', views.ReviewDeleteView.as_view(), name='review-delete'),
    path('review-restore/<int:pk>/', views.review_restore, name='review-restore'),
    path('service-add/<str:code>/', views.service_add, name='service-add'),
    path('service-delete/<int:pk>/', views.service_delete, name='service-delete'),
    path('bill/<str:code>/', views.BillView.as_view(), name='booking-bill'),
    path('reports/', views.ReportsView.as_view(), name='reports'),
]
