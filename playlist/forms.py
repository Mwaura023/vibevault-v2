# playlist/forms.py
from datetime import datetime
from django import forms
from django.forms import modelformset_factory
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Event, TicketOption, Playlist


class EventForm(forms.ModelForm):
    event_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True,
        label="Event Date"
    )
    event_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=True,
        label="Event Time"
    )

    class Meta:
        model = Event
        fields = ['name', 'genre', 'custom_genre', 'venue', 'description', 'ticket_link', 'image_url']

    def save(self, commit=True):
        instance = super().save(commit=False)
        date = self.cleaned_data.get('event_date')
        time = self.cleaned_data.get('event_time')
        if date and time:
            instance.date = datetime.combine(date, time)
        if commit:
            instance.save()
        return instance


class TicketOptionForm(forms.ModelForm):
    class Meta:
        model = TicketOption
        fields = ['label', 'price']
        widgets = {
            'label': forms.TextInput(attrs={'placeholder': 'e.g. VIP, Regular, Early Bird'}),
            'price': forms.TextInput(attrs={'placeholder': 'e.g. Free, Ksh 500, Ksh 2000'}),
        }


TicketOptionFormSet = modelformset_factory(
    TicketOption,
    form=TicketOptionForm,
    extra=1,
    can_delete=True
)


# -------------------------
# Signup form (simple)
# -------------------------
class SignupForm(UserCreationForm):
    email = forms.EmailField(required=False, help_text="Optional — we won't spam you")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super(SignupForm, self).__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'Display name', 'autocomplete': 'username'})
        self.fields['email'].widget.attrs.update({'placeholder': 'Email (optional)', 'autocomplete': 'email'})
        self.fields['password1'].widget.attrs.update({'autocomplete': 'new-password'})
        self.fields['password2'].widget.attrs.update({'autocomplete': 'new-password'})


class PlaylistForm(forms.ModelForm):
    class Meta:
        model = Playlist
        fields = ['title', 'description', 'category', 'spotify_link', 'image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter playlist name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write a short vibe description (optional)',
                'rows': 3
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'spotify_link': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Paste your Spotify link (optional)'
            }),
            'image': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Paste an image link (optional)'
            }),
        }