from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone
from django.utils.text import slugify


class ActiveManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class RoomType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(allow_unicode=True, unique=True, editable=False)
    description = models.TextField()
    price_per_night = models.PositiveIntegerField()
    capacity = models.PositiveSmallIntegerField()
    area = models.PositiveSmallIntegerField()
    photo = models.ImageField(upload_to='rooms/')
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def _unique_slug(self):
        base = slugify(self.name, allow_unicode=True) or 'room'
        limit = self._meta.get_field('slug').max_length
        candidate = base[:limit]
        # Deleted types keep their URLs in case they are restored.
        existing = RoomType.all_objects.exclude(pk=self.pk)
        number = 2
        while existing.filter(slug=candidate).exists():
            suffix = f'-{number}'
            candidate = base[:limit - len(suffix)] + suffix
            number += 1
        return candidate

    @transaction.atomic
    def save(self, *args, **kwargs):
        self.name = self.name.strip()
        if not self.slug:
            self.slug = self._unique_slug()
        super().save(*args, **kwargs)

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


class Room(models.Model):
    number = models.CharField(max_length=4, unique=True)
    floor = models.PositiveSmallIntegerField(editable=False)
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name='rooms')
    status = models.CharField(max_length=10, choices=[('free', 'Холӣ'), ('occupied', 'Банд'), ('cleaning', 'Дар ҳоли тозакунӣ'), ('repair', 'Дар таъмир')], default='free')
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def clean(self):
        super().clean()
        number = str(self.number or '').strip()
        digits = number[:-1] if number[-1:].isalpha() else number
        if not digits.isdecimal() or len(number) > self._meta.get_field('number').max_length:
            raise ValidationError({
                'number': 'Рақами ҳуҷраро бо рақамҳо ва то як ҳарф дар охир нависед (101 ё 10A).',
            })
        self.number = number
        self.floor = int(digits) // 100

    def save(self, *args, **kwargs):
        self.full_clean()
        fields = kwargs.get('update_fields')
        if fields and 'number' in fields:
            kwargs['update_fields'] = set(fields) | {'floor'}
        super().save(*args, **kwargs)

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
