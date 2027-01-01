from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class RoomType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, editable=False)
    description = models.TextField()
    price_per_night = models.PositiveIntegerField()
    capacity = models.PositiveSmallIntegerField()
    area = models.PositiveSmallIntegerField()
    photo = models.ImageField(upload_to='rooms/')
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ActiveManager()
    all_objects = models.Manager()

    def save(self, *args, **kwargs):
        self.name = self.name.strip()
        if self.pk is None:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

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
        return self.name


class Room(models.Model):
    number = models.CharField(max_length=4, unique=True)
    floor = models.PositiveSmallIntegerField(editable=False)
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name='rooms')
    status = models.CharField(max_length=10, choices=[('free', 'Free'), ('occupied', 'Occupied'), ('cleaning', 'Cleaning'), ('repair', 'Repair')], default='free')
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = ActiveManager()
    all_objects = models.Manager()

    def save(self, *args, **kwargs):
        self.floor = int(self.number) // 100
        super().save(*args, **kwargs)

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
        return self.number

