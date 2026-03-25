import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supermarket.settings')
import django
django.setup()
from store.models import Product
print("Products:", [(p.name, p.price, p.stock_quantity) for p in Product.objects.all()])
