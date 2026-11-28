from django.contrib import admin

from .models import Manufacturer, Category, Product, ProductImage

admin.site.register([
    Manufacturer,
    Category,
    Product,
    ProductImage,
])
