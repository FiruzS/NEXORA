from django.apps import AppConfig
from django.db.models.signals import post_migrate

class ShopConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shop'

    def ready(self):
        from django.contrib.auth.models import User

        def create_superuser(sender, **kwargs):
            if not User.objects.filter(username='admin').exists():
                User.objects.create_superuser('admin', 'admin@example.com', 'admin123')

        post_migrate.connect(create_superuser, sender=self)