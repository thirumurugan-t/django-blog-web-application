from django.core.management.base import BaseCommand
from blog.models import Category  # replace 'your_app_name' with your app

class Command(BaseCommand):
    help = "Populate categories with sample data"

    def handle(self, *args, **options):
        Category.objects.all().delete()
        categories = [
            "Technology",
            "Food",
            "Sports",
            "Art",
            "Science"
        ]

        for category in categories:
            Category.objects.create(name=category)

            self.stdout.write(self.style.SUCCESS(f"✅ Successfully populated category: {category}"))

           



            self.stdout.write(self.style.SUCCESS("✅ Successfully populated posts"))
