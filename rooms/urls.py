from django.urls import path

from . import views

urlpatterns = [
    path('roomtype-create/', views.RoomTypeCreateView.as_view(), name='roomtype-create'),
    path('roomtype-update/<slug:slug>/', views.RoomTypeUpdateView.as_view(), name='roomtype-update'),
    path('roomtype-delete/<slug:slug>/', views.RoomTypeDeleteView.as_view(), name='roomtype-delete'),
]
