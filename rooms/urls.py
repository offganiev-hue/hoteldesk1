from django.urls import path

from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('room/<slug:slug>/', views.RoomTypeDetailView.as_view(), name='roomtype-detail'),
    path('roomtype-create/', views.RoomTypeCreateView.as_view(), name='roomtype-create'),
    path('roomtype-update/<slug:slug>/', views.RoomTypeUpdateView.as_view(), name='roomtype-update'),
    path('roomtype-delete/<slug:slug>/', views.RoomTypeDeleteView.as_view(), name='roomtype-delete'),
    path('rooms/', views.RoomBoardView.as_view(), name='room-board'),
    path('room-create/', views.RoomCreateView.as_view(), name='room-create'),
    path('room-update/<int:pk>/', views.RoomUpdateView.as_view(), name='room-update'),
    path('room-delete/<int:pk>/', views.RoomDeleteView.as_view(), name='room-delete'),
    path('room-status/<int:pk>/', views.room_status, name='room-status'),
    path('trash/', views.TrashView.as_view(), name='trash'),
    path('roomtype-restore/<int:pk>/', views.roomtype_restore, name='roomtype-restore'),
    path('room-restore/<int:pk>/', views.room_restore, name='room-restore'),
    path('delete-forever/<str:model>/<int:pk>/', views.delete_forever, name='delete-forever'),
]
