from django import forms
from django.utils import timezone

from .models import Booking, Review


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['check_in', 'check_out', 'guests', 'note']
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date'}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get('check_in')
        check_out = cleaned.get('check_out')

        if check_in and check_in < timezone.localdate():
            self.add_error('check_in', 'Check-in can not be in the past.')
        if check_in and check_out:
            if check_out <= check_in:
                self.add_error('check_out', 'Check-out must be after check-in.')
            elif (check_out - check_in).days > 30:
                self.add_error('check_out', 'You can book 30 nights or less.')
        return cleaned


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']

    def clean_text(self):
        text = self.cleaned_data['text']
        if len(text) < 10:
            raise forms.ValidationError('The review must have at least 10 characters.')
        return text
