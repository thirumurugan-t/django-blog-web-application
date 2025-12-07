from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User

# Create your models here


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    image_url = models.ImageField(upload_to='posts/images', null=True,max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    is_published = models.BooleanField(default=False)
    

    def save(self, *args, **kwargs):
        self.slug = slugify(self.title)
        super().save(*args, **kwargs)
        
    @property
    def formatted_img_url(self):
        if not self.image_url:
            return None

        path = str(self.image_url)

        if path.startswith(('http://', 'https://')):
            return path

        try:
            return self.image_url.url
        except ValueError:
            return None

    
    
class About(models.Model):
    content = models.TextField()
    
    def __str__(self):
        return self.content
