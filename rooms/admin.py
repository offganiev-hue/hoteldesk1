from django.contrib import admin
from .models import Room,RoomType
# Register your models here.
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['number','floor','room_type','status']
    list_filter = ['is_deleted']
    search_fields = ['number']
    readonly_fields = ['floor']

    def get_queryset(self, request):
        return Room.all_objects.all()



@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ['name','price_per_night','capacity','slug']
    list_filter = ['is_deleted']
    search_fields = ['name']
    readonly_fields = ['slug']

    def get_queryset(self, request):
        return RoomType.all_objects.all()
