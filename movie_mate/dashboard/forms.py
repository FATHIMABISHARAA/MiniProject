# dashboard/forms.py
from django import forms
from .models import theatre

class TheatreForm(forms.ModelForm):
    class Meta:
        model = theatre
        exclude = ['theatre_manager']  # Exclude the theatre_manager field

    def __init__(self, *args, **kwargs):
        super(TheatreForm, self).__init__(*args, **kwargs)
        # Example customization: setting a custom widget for the phone field
        self.fields['phone'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Enter phone number'})
