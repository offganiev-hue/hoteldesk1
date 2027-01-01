from django.contrib import admin
from .models import Booking, Review,ServiceOrder
# Register your models here.
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['code','guest','room','check_in','check_out','nights','price_per_night','total_price','status']
    list_filter = ['status','check_in']
    search_fields = ['code']
    readonly_fields = ['code','nights','price_per_night','total_price']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['room_type','guest','rating','created_at','is_deleted']
    list_filter = ['is_deleted']
    search_fields = ['text']

    def get_queryset(self, request):
        return Review.all_objects.all()


@admin.register(ServiceOrder)
class ServiceOrderAdmin(admin.ModelAdmin):
    list_display = ['booking','service','quantity','price','total','added_by']
    list_filter = ['service']
    readonly_fields = ['price','total']
