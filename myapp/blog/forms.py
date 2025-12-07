from django import forms
from blog.models import Post, Category
from django.contrib.auth.models import User
from django.contrib.auth import authenticate

class ContactForm(forms.Form):
    name = forms.CharField(label="Name",max_length=100,required=True)
    email = forms.EmailField(label="Email",max_length=100,required=True)
    message = forms.CharField(label="Message",widget=forms.Textarea)


class RegisterForm(forms.ModelForm):
    username = forms.CharField(label="Username",max_length=100,required=True)
    email = forms.EmailField(label="Email",max_length=100,required=True)
    password = forms.CharField(label="Password",max_length=100,required=True)
    password_confirm = forms.CharField(label="Confirm Password",max_length=100)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Passwords do not match.")



class LoginForm(forms.Form):
    username = forms.CharField(label="Username",max_length=100,required=True)
    password = forms.CharField(label="Password",max_length=100,required=True)
    
    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        if username and password:
           user: authenticate = authenticate(username=username, password=password)
           if not user:
               raise forms.ValidationError("Invalid username or password.")
           
           
class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(label="Email",max_length=100,required=True)
    
    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
    
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError("User with this email does not exist.")
        
        
class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(label="New Password",max_length=100,required=True)
    confirm_password = forms.CharField(label="Confirm Password",max_length=100,required=True)
    
    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        if new_password and confirm_password and new_password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        
class NewPostForm(forms.ModelForm):
    title = forms.CharField(label="Title",max_length=200,required=True)
    content = forms.CharField(label="Content",widget=forms.Textarea,required=True)
    # image_url = forms.URLField(label="Image URL",max_length=500,required=False)
    category = forms.ModelChoiceField(label="Category",queryset=Category.objects.all(),required=True)
    image_url = forms.ImageField(label="Image URL",required=False,max_length=500)
    
    class Meta:
        model = Post
        fields = ['title', 'content', 'category', 'image_url']  # 'image_url' can be added if needed
        
    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        content = cleaned_data.get('content')
        category = cleaned_data.get('category')
        
        if title and len(title)<5:
            raise forms.ValidationError("Title must be at least 5 characters long.")
        if content and len(content)<10:
            raise forms.ValidationError("Content must be at least 10 characters long.")
       

    def save(self, commit = ...):
        post = super().save(commit)
        cleaned_data = super().clean()
        if cleaned_data.get('image_url'):
            post.image_url = cleaned_data.get('image_url')
        else:
            post.image_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ac/No_image_available.svg/450px-No_image_available.svg.png?20251111182856"
        if commit:
            post.save()
        return post
    