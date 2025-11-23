from django import forms
from userauth.models import UserProfile



class UserProfileForm(forms.modelForm):
    class Meta:
        model = UserProfile
        fields = ("picture")