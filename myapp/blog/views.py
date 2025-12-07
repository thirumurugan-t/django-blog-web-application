from unicodedata import category
from django.conf import settings
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse
from django.shortcuts import redirect
from blog.models import Category, Post,About
from django.http import Http404
from django.core.paginator import Paginator
import logging
from .forms import ContactForm, ForgotPasswordForm, LoginForm, NewPostForm,RegisterForm, ResetPasswordForm
from django.http import HttpResponseBadRequest
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_decode
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import permission_required


# Create your views here.
# posts = [
#         {'id': 1, 'title': 'post 1', 'content': 'content of post 1'},
#         {'id': 2, 'title': 'post 2', 'content': 'content of post 2'},
#         {'id': 3, 'title': 'post 3', 'content': 'content of post 3'},
#         {'id': 4, 'title': 'post 4', 'content': 'content of post 4'},
#     ]
def index(request):
    posts = Post.objects.all()
   
    blog_title = "Latest posts"
    #getting all posts from db
    all_posts = Post.objects.filter(is_published=True).order_by('-created_at')
    
    #pagination
    paginator = Paginator(all_posts, 5) # Show 5 posts per page.
    page_number = request.GET.get('page') # Get the page number from the query parameters
    page_obj = paginator.get_page(page_number) # Get the posts for the current page

    return render(request, 'index.html', {
        "blog_title": blog_title,
        # "posts": posts
        "page_obj": page_obj
        
    })

@login_required
@permission_required('blog.view_post', raise_exception=True)
def detail(request,slug):
    #static data
#    post = next(post for post in posts if post["id"] == int(post_id))
#    Logger = logging.getLogger("TESTING")
#    Logger.debug(f"post id is {post}")
   try:
    post = Post.objects.get(slug=slug)
    related_posts = Post.objects.filter(category=post.category).exclude(pk=post.id)
   except Post.DoesNotExist:
    raise Http404("Post does not exist")
   
   return render(request,'detail.html',{
        "post": post,
        "related_posts": related_posts
   })

def old_url_view(request):
    return redirect("new_url")

def new_url_view(request):
    return HttpResponse("Hello, You are at new_url_view page.")

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        name = request.POST.get("name")
        email = request.POST.get("email")
        message = request.POST.get("message")
        if form.is_valid():
          
            # Here you can handle the form data, e.g., send an email or save it to the database
            print(f"Received contact form submission: Name={name}, Email={email}, Message={message}")
            return render(request, "contact.html", {
                "form": ContactForm(),  # new empty form after submission
                "success": True,
            })
        else:
            # return HttpResponseBadRequest("Invalid form data. Please try again.")
            print("Invalid form data. Please try again.")
        return render(request, "contact.html", {"form": form, "name": name, "email": email, "message": message})
    return render(request, "contact.html")

def about(request):
    about_content = About.objects.first()
    if about_content:
        about_content = about_content.content
    else:
        about_content = "About content not found"
    return render(request, "about.html", {
        "about_content": about_content
    })
    
def register(request):
    form = RegisterForm()
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
         user = form.save(commit=False) # Create the user object, but don't save it yet
         user.set_password(form.cleaned_data["password"])
         user.save()
         readers_group, created = Group.objects.get_or_create(name="Readers")
         user.groups.add(readers_group)
         print("Registration successful")
         messages.success(request, "Registration successful")
         return redirect("blog:login") # Redirect to the dashboard page
    return render(request, "register.html",{
        "form": form})


def login(request):
    form = LoginForm()
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
           
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user is not None:
                auth_login(request, user)
                print("Login successful")          
                return redirect("blog:dashboard") # Redirect to the dashboard page
            # messages.success(request, "Login successful")
            # return redirect("index.html")
    return render(request, "login.html",{
        "form": form
    
    })
    
def dashboard(request):
   
    blog_title = "My posts"
       # Filter posts belonging ONLY to logged-in user
    all_posts = Post.objects.filter(user=request.user)
    print("All user posts:", all_posts)
    paginator = Paginator(all_posts, 5) # Show 5 posts per page.
    page_number = request.GET.get('page') # Get the page number from the query parameters
    page_obj = paginator.get_page(page_number) # Get the posts for the current page
    print("User posts fetched for dashboard", page_obj)
    return render(request, "dashboard.html",{
        "blog_title": blog_title,
        "page_obj": page_obj,
    })

def logout(request):
    auth_logout(request)
    return redirect("blog:login")


def forgot_password(request):
    if request.method == "POST":
        form = ForgotPasswordForm(request.POST)
        
        if form.is_valid():
            email = form.cleaned_data.get('email')
            user = User.objects.filter(email=email).first()
            
            if user:
                try:
                    token = default_token_generator.make_token(user)
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    current_site = get_current_site(request)
                    domain = current_site.domain
                    subject = "Password Reset Request"
                    
                    # Render HTML message
                    html_message = render_to_string("reset_password_email.html", {
                        "user": user,
                        "domain": domain,
                        "uid": uid,
                        "token": token
                    })
                    
                    # Plain text fallback (required)
                    plain_message = f"Hello {user.username},\n\nClick the link to reset your password: http://{domain}/reset/{uid}/{token}/"
                    
                    # Send with both plain text and HTML
                    send_mail(
                        subject=subject,
                        message=plain_message,  # Plain text version
                        from_email=settings.EMAIL_HOST_USER,  # Use settings email
                        recipient_list=[email],
                        html_message=html_message,  # HTML version
                        fail_silently=False
                    )
                    
                    messages.success(request, "Password reset email sent. Please check your inbox.")
                    return redirect('blog:forgot_password')
                    
                except Exception as e:
                    messages.error(request, "Failed to send email. Please try again later.")
                    print(f"Email error: {e}")
    else:
        form = ForgotPasswordForm()
    
    return render(request, "forgot_password.html", {
        "form": form
    })



def reset_password(request, uidb64, token):
    if request.method == "POST":
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data.get('new_password')
            confirm_password = form.cleaned_data.get('confirm_password')

            try:
                # Decode the user ID from base64
                uid = urlsafe_base64_decode(uidb64).decode()
                user = User.objects.get(pk=uid)

                # Validate token
                if default_token_generator.check_token(user, token):
                    user.set_password(new_password)
                    user.save()
                    messages.success(request, "Password has been reset successfully.")
                    return redirect('blog:login')
                else:
                    messages.error(request, "The reset link is invalid or has expired.")

            except (TypeError, ValueError, OverflowError, User.DoesNotExist):
                messages.error(request, "The reset link is invalid or has expired.")

    else:
        form = ResetPasswordForm()

    return render(request, "reset_password.html", {"form": form})


@login_required
@permission_required('blog.add_post', raise_exception=True)
def new_post(request):
    categories = Category.objects.all()
    form = NewPostForm(request.POST,request.FILES)
    if request.method == "POST":
       
        if form.is_valid():
            title = form.cleaned_data.get("title")
            content = form.cleaned_data.get("content")
            category = form.cleaned_data.get("category")
            image_url = form.cleaned_data.get("image_url")
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            messages.success(request, "Post created successfully.")
            return redirect("blog:dashboard")
    else:
        form = NewPostForm()

    return render(request, "new_post.html", {"categories": categories, "form": form})

@login_required
@permission_required('blog.change_post', raise_exception=True)
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id, user=request.user)
    categories = Category.objects.all()

    if request.method == "POST":
        form = NewPostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully.")
            return redirect("blog:dashboard")
    else:
        form = NewPostForm(instance=post)

    return render(request, "edit_post.html", {"form": form, "post": post, "categories": categories})

@login_required
@permission_required('blog.delete_post', raise_exception=True)
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id, user=request.user)
    post.delete()
    messages.success(request, "Post deleted successfully.")
    return redirect("blog:dashboard")

@login_required
@permission_required('blog.can_publish', raise_exception=True)
def publish_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id, user=request.user)
    post.is_published = True
    post.save()
    messages.success(request, "Post published successfully.")
    return redirect("blog:dashboard")