from django.urls import path

from .views import HomeView, RegisterView, VerifyView, ResendCodeView, UserLoginView, UserLogOutView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('verify/<int:pk>/', VerifyView.as_view(), name='verify'),
    path('verify/<int:pk>/', VerifyView.as_view(), name='verify'),
    path('resend/<int:pk>/', ResendCodeView.as_view(), name='resend_code'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogOutView.as_view(), name='logout'),
    path('', HomeView.as_view(), name='views'),
]
