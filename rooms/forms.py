from django import forms


from .models import RoomType

class RoomTypeForm(forms.ModelForm):
    class Meta:
        model = RoomType
        fields = ['name', 'description', 'price_per_night', 'capacity', 'area', 'photo']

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
