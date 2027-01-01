from django.shortcuts import redirect, render, get_object_or_404
import secrets
from django.core.mail import send_mail
from .models import User, EmailCode
from django.views.generic import CreateView, TemplateView, View
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView


def send_code(user):
    code = str(secrets.randbelow(900000)+100000)
    EmailCode.objects.create(code=code,user=user) 
    send_mail(
        subject='HotelDesk: Email confirmation',
        message=f'here your code to  confirmation your email {code}',
        from_email=None,
        recipient_list=[user.email]
    )


class RegisterView(CreateView):
    model = User
    fields = ['username', 'email']
    template_name = 'accounts/register.html'

    def form_password(self, form):
        password = self.request.POST.get('password')
        password2 = self.request.POST.get('password2')

        if not password or password != password2:
            form.add_error(None, 'Enter the same password twice.')
            return self.form_invalid(form)

        user = form.save(commit=False)
        user.set_password(password)
        user.is_active = False
        code = send_code(user)
        user.save()

        EmailCode.objects.create(user=user, code=code)
        self.request.session['verify_user_id'] = user.pk
        return redirect('verify', user.pk)


class VerifyView(TemplateView):
    template_name = 'accounts/verify.html'

    def post(self, request, pk):
        if request.session.get('verify_user_id') != pk:
            return redirect('register')

        email_code = get_object_or_404(EmailCode, user_id=pk, user__is_active=False)
        code = request.POST.get('code', '').strip()

        if timezone.now() - email_code.created_at >= timedelta(minutes=10):
            return render(request, self.template_name, {'error': '10 minute end', 'pk': pk})

        if email_code.code != code:
            return render(request, self.template_name, {'error': 'wrong code.', 'pk': pk})

        user = email_code.user
        user.is_active = True
        user.save()
        email_code.delete()
        del request.session['verify_user_id']
        login(request, user)
        return redirect('home')


class ResendCodeView(View):
    def post(self, request, pk):
        if request.session.get('verify_user_id') != pk:
            return redirect('register')
        email_code = get_object_or_404(EmailCode, user_id=pk, user__is_active=False)

        email_code.code = send_code(email_code.user)
        email_code.created_at = timezone.now()
        email_code.save()
        return redirect('verify', pk)


class UserLoginView(LoginView):
    template_name = 'accounts/login.html'


class HomeView(TemplateView):
    template_name = 'base.html'


class UserLogOutView(LogoutView):
    next_page = 'login'

class ResetView(View):
    template_name = 'accounts/reset.html'
    
    
    
    def get(self,request):
        return render(request,self.template_name)
    
    
    
    def post(self, request):
        email = request.POST.get('email', '').strip()
        user = User.objects.filter(email=email, is_active=True).first()
        if not user:
            error = 'no user have this email'
            return render(request, self.template_name, {'error': error})
        
        send_code(user)
        return redirect('reset', user.pk)
    
    