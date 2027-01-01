from django import forms
from django.utils.text import slugify

from .models import Room, RoomType

class RoomTypeForm(forms.ModelForm):
    class Meta:
        model = RoomType
        fields = ['name', 'description', 'price_per_night', 'capacity', 'area', 'photo']

    def clean_name(self):
        name = self.cleaned_data['name']
        slug = slugify(name)
        others = RoomType.all_objects.exclude(pk=self.instance.pk)
        if not slug:
            raise forms.ValidationError('Use Latin letters in the name.')
        if others.filter(name=name).exists() or others.filter(slug=slug).exists():
            raise forms.ValidationError('This name is already used.')
        return name

    def clean_price_per_night(self):
        price_per_night = self.cleaned_data['price_per_night']
        if price_per_night < 100000:
            raise forms.ValidationError('The price per night must be at least 100000.')
        return price_per_night

    def clean_capacity(self):
        capacity = self.cleaned_data['capacity']
        if capacity < 1 or capacity > 10:
            raise forms.ValidationError('The capacity must be between 1 and 10.')
        return capacity


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['number', 'room_type']

    def clean_number(self):
        number = self.cleaned_data['number']
        if not number.isdigit() or len(number) < 3:
            raise forms.ValidationError('The number must have 3 or 4 digits.')
        if Room.all_objects.filter(number=number).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This number is already used.')
        return number
