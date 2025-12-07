from django.core.management.base import BaseCommand
from blog.models import Post  # replace 'your_app_name' with your app
import random
from blog.models import Category

class Command(BaseCommand):
    help = "Populate posts with sample data"

    def handle(self, *args, **options):
        Post.objects.all().delete()
        titles = [
            "Unlocking the Secrets of Modern AI",
            "The Future of Renewable Energy in 2025",
            "10 Tips for Better Remote Team Collaboration",
            "How to Build Scalable Web Applications",
            "Exploring the Hidden Gems of South India",
            "Cybersecurity Trends You Can’t Ignore",
            "The Rise of Sustainable Fashion Brands",
            "Mastering Time Management for Busy Developers",
            "Why Cloud Computing Is Changing Everything",
            "Lessons Learned from Startup Failures",
            "The Art of Minimalist Living",
            "Understanding Blockchain Beyond Cryptocurrency",
            "A Beginner’s Guide to Stock Market Investing",
            "The Role of Automation in Industry 4.0",
            "How to Improve Your Writing with AI Tools",
            "Travel Hacks for Affordable International Trips",
            "The Psychology Behind Consumer Decisions",
            "Building Healthy Habits That Last",
            "Exploring the World of Open Source Contributions",
            "What Every Entrepreneur Should Know About Leadership"
        ]

        contents = [
        "The rapid adoption of AI analytics in sports is helping teams optimize performance and predict player fatigue before it happens.",
        "Advancements in quantum computing are reshaping encryption and pushing the boundaries of computational speed beyond imagination.",
        "Virtual reality exhibitions are transforming the way audiences experience modern art by merging creativity with immersive technology.",
        "Scientists recently developed biodegradable sensors that monitor air pollution in real-time without harming the environment.",
        "The rise of wearable fitness tech is making personal health tracking more accurate and accessible to everyday athletes.",
        "Machine learning is revolutionizing video game development by enabling more adaptive, human-like NPC behavior.",
        "Street artists are using projection mapping to bring urban walls to life with dynamic, tech-driven murals.",
        "Astronomers have discovered a new exoplanet that might support microbial life, reigniting debates on interstellar colonization.",
        "Esports has become a billion-dollar industry, blurring the lines between traditional sports and digital competition.",
        "3D printing in biomedical science is enabling the creation of artificial organs, promising a new era in transplant medicine.",
        "Athletes are increasingly using data-driven biomechanics to fine-tune movements and avoid injury during training.",
        "AI-generated art is challenging our understanding of creativity and the definition of what it means to be an artist.",
        "Scientists are using nanotechnology to develop ultra-efficient solar panels that can even harvest energy in low light.",
        "Robotics and automation continue to redefine manufacturing efficiency, boosting both productivity and precision.",
        "The fusion of music and AI composition tools is enabling artists to experiment with entirely new sounds and genres.",
        "Genetic engineering breakthroughs are paving the way for disease-resistant crops and sustainable food solutions.",
        "Augmented reality apps are enhancing sports training by simulating real-time tactical decision-making scenarios.",
        "Digital art NFTs are reshaping the global art economy, empowering artists to sell directly to collectors worldwide.",
        "Researchers have discovered a new species of deep-sea organism that thrives under extreme pressure, expanding our understanding of evolution.",
        "5G technology is revolutionizing live sports broadcasting by enabling ultra-low latency streaming and real-time analytics."
    ]


        image_urls = [
            f"https://picsum.photos/seed/{i}/800/400" for i in range(1, 21)
        ]
        categories = Category.objects.all()
        for title, content, image_url in zip(titles, contents, image_urls):
            category = random.choice(categories)
            Post.objects.create(title=title, content=content, image_url=image_url, category=category)

        self.stdout.write(self.style.SUCCESS("✅ Successfully populated posts"))
