from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView, LogoutView
from django.core.mail import send_mail
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

import secrets
from .forms import ForgotPasswordForm, ProfileForm, RegisterForm, ResetPasswordForm
from .models import EmailCode, User


def send_code(user):
    user.codes.all().delete()
    code = str(secrets.randbelow(900000) + 100000)
    EmailCode.objects.create(user=user, code=code)
    send_mail('HotelDesk code', f'Your code: {code}', None, [user.email])


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'accounts/register.html'

    def form_valid(self, form):
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password1'])
        user.is_active = False
        user.save()
        send_code(user)
        return redirect('verify-code', user.pk)


def verify_code(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=False, last_login=None)
    error = None

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        if user.codes.filter(code=code).exists():
            user.is_active = True
            user.save()
            user.groups.add(Group.objects.get(name='Guests'))
            user.codes.all().delete()
            login(request, user)
            return redirect('home')
        error = 'Wrong code.'

    return render(request, 'accounts/verify.html', {'pk': pk, 'error': error})


def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=False, last_login=None)
    if request.method == 'POST':
        send_code(user)
    return redirect('verify-code', pk)


class UserLoginView(LoginView):
    template_name = 'accounts/login.html'


class UserLogOutView(LogoutView):
    next_page = 'login'


def forgot_password(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            user = User.objects.filter(email__iexact=form.cleaned_data['email'], is_active=True).first()
            if user:
                send_code(user)
                return redirect('reset-password', user.pk)
            form.add_error('email', 'No active user with this email.')
    else:
        form = ForgotPasswordForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})


def reset_password(request, pk):
    user = get_object_or_404(User, pk=pk, is_active=True)

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            if user.codes.filter(code=form.cleaned_data['code']).exists():
                user.set_password(form.cleaned_data['password1'])
                user.save()
                user.codes.all().delete()
                return redirect('login')
            form.add_error('code', 'Wrong code.')
    else:
        form = ResetPasswordForm()

    return render(request, 'accounts/reset_password.html', {'form': form})


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        bookings = self.request.user.bookings.select_related('room__room_type')
        finished = bookings.filter(status='checked_out')
        context['bookings'] = bookings.order_by('-created_at')[:5]
        context['stats'] = finished.aggregate(nights=Sum('nights'), money=Sum('total_price'))
        return context


class ProfileEditView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        return self.request.user


class MyPermissionsView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/my_permissions.html'
