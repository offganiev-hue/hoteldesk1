from django.utils import timezone
from rooms.models import ActiveManager
import secrets
from django.conf import settings
from django.db import models

PRICES = {'breakfast': 80000, 'transfer': 150000, 'laundry': 50000, 'spa': 200000}

class Booking(models.Model):
    code = models.CharField(max_length=10, unique=True, editable=False)
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey('rooms.Room', on_delete=models.PROTECT, related_name='bookings')
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveSmallIntegerField()
    note = models.TextField(blank=True)
    nights = models.PositiveSmallIntegerField(editable=False)
    price_per_night = models.PositiveIntegerField(editable=False)
    total_price = models.PositiveIntegerField(editable=False)
    status = models.CharField(max_length=12, choices=[('pending', 'Waiting'), ('confirmed', 'Confirmed'), ('checked_in', 'In the hotel'), ('checked_out', 'Checked out'), ('cancelled', 'Cancelled')], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        permissions = [
            ('view_all_bookings','can see all bookings'),
            ('check_in_guest',"can check in and out"),
            ('view_reports', 'can see reports'),
        ]

    def save(self, *args, **kwargs):
        if self.pk is None:
            self.code = 'BK-' + secrets.token_hex(3).upper()
            self.price_per_night = self.room.room_type.price_per_night
        self.nights = (self.check_out - self.check_in).days
        total = self.nights * self.price_per_night
        if self.nights >= 7:
            total = total * 90 // 100
        self.total_price = total
        super().save(*args, **kwargs)

class Review(models.Model):
    room_type = models.ForeignKey('rooms.RoomType', on_delete=models.CASCADE, related_name='reviews')
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    text = models.TextField()
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ActiveManager()        
    all_objects = models.Manager()   
    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save()

    def hard_delete(self):
        super().delete()

    def __str__(self):
        return self.text

        
class ServiceOrder(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='services')
    service = models.CharField(max_length=10, choices=[('breakfast', 'Breakfast'), ('transfer', 'Airport transfer'), ('laundry', 'Laundry'), ('spa', 'Spa')])
    quantity = models.PositiveSmallIntegerField(default=1)
    price = models.PositiveIntegerField(editable=False)
    total = models.PositiveIntegerField(editable=False)
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='added_services')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.pk is None:
            self.price = PRICES[self.service]
        self.total = self.price * self.quantity
        super().save(*args, **kwargs)