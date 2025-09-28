from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Task


"""
Doctags:
email is not part of this UserCreationForm so it should be redeclated
there are 3 ways of adding form control to the fields because of the following reason:
1) for redeclated input field, a part of model but not UserCreationForm
2) Part of UserCreation form and Model
3) Part of UserCreation form but not model so should be overridden using super()
"""
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required = True, widget = forms.EmailInput(attrs = {'class':"form-control"}))
    class Meta:
        model = User
        fields = ['username','email','password1', 'password2']

        widgets = {
            'username': forms.TextInput(attrs = {'class':'form-control'}),
            "password1": forms.PasswordInput(attrs = {'class':"form-control"})
        }

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['password1'].widget.attrs.update({'class':"form-control"})
        self.fields['password2'].widget.attrs.update({'class':"form-control"})

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task 
        fields = ['title','completed']
        widgets = {
            'title': forms.TextInput(attrs = {'class':'form-control'}),
            'completed': forms.CheckboxInput(attrs = {'class':'form-check-input'})
        }
