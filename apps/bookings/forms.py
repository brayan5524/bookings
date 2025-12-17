# bookings/forms.py
from django import forms
from .models import Customer, Booking
from django.core.exceptions import ValidationError
from django.utils.timezone import now



class CustomerForm(forms.Form):
    first_name = forms.CharField(max_length=100)
    last_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    phone = forms.CharField(max_length=50)

    
class BookingSearchForm(forms.Form):
    checkin = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    checkout = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    guests = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )


class EditBookingDatesForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['checkin', 'checkout']

        widgets = {
            'checkin': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'checkout': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        today = now().date().isoformat()

        self.fields['checkin'].widget.attrs['min'] = today
        self.fields['checkout'].widget.attrs['min'] = today