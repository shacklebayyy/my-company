from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User, Company


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'portal-input',
            'placeholder': 'your@email.com',
            'autofocus': True,
            'id': 'id_login_email',
        }),
        label='Email Address',
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'portal-input',
            'placeholder': '••••••••',
            'id': 'id_login_password',
        }),
        label='Password',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Email Address'


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'portal-input', 'placeholder': '••••••••'}),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'portal-input', 'placeholder': '••••••••'}),
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'portal-input', 'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'class': 'portal-input', 'placeholder': 'Last name'}),
            'email': forms.EmailInput(attrs={'class': 'portal-input', 'placeholder': 'your@email.com'}),
            'phone_number': forms.TextInput(attrs={'class': 'portal-input', 'placeholder': '+254 700 000 000'}),
        }

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return p2

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.set_password(self.cleaned_data['password1'])
        user.role = 'CLIENT'
        if commit:
            user.save()
        return user


class CompanySetupForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'industry', 'size', 'email', 'phone', 'address', 'website']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'portal-input', 'placeholder': 'Organization / Company name'}),
            'industry': forms.Select(attrs={'class': 'portal-select'}),
            'size': forms.Select(attrs={'class': 'portal-select'}),
            'email': forms.EmailInput(attrs={'class': 'portal-input', 'placeholder': 'company@email.com'}),
            'phone': forms.TextInput(attrs={'class': 'portal-input', 'placeholder': '+254 700 000 000'}),
            'address': forms.Textarea(attrs={'class': 'portal-textarea', 'rows': 3, 'placeholder': 'Physical address'}),
            'website': forms.URLInput(attrs={'class': 'portal-input', 'placeholder': 'https://yourwebsite.com'}),
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number', 'bio', 'avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'portal-input'}),
            'last_name': forms.TextInput(attrs={'class': 'portal-input'}),
            'phone_number': forms.TextInput(attrs={'class': 'portal-input'}),
            'bio': forms.Textarea(attrs={'class': 'portal-textarea', 'rows': 3}),
        }


class OTPForm(forms.Form):
    otp = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'portal-input otp-input',
            'placeholder': '000000',
            'maxlength': '6',
            'inputmode': 'numeric',
            'autocomplete': 'one-time-code',
        }),
        label='Verification Code',
    )
