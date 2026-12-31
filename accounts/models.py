from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=13, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
class EmailCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)