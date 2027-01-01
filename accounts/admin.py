from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, EmailCode


@admin.register(User)
class MyUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone', 'is_active', 'is_staff']
    list_filter = ['is_active', 'groups']
    search_fields = ['username', 'email', 'phone']
    fieldsets = UserAdmin.fieldsets + (
        ('HotelDesk', {'fields': ['phone', 'avatar']}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('HotelDesk', {'fields': ['email']}),
    )


@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at']
    search_fields = ['user__username', 'user__email']
