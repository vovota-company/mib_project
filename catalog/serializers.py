from rest_framework import serializers
from .models import Manufacturer,Category,Product,ProductImage
class ManufacturerSerializer(serializers.ModelSerializer):
 class Meta:model=Manufacturer;fields="__all__"
class CategorySerializer(serializers.ModelSerializer):
 class Meta:model=Category;fields="__all__"
class ProductImageSerializer(serializers.ModelSerializer):
 class Meta:model=ProductImage;fields=["id","image","is_primary"]
class ProductSerializer(serializers.ModelSerializer):
 manufacturer_name=serializers.CharField(source="manufacturer.name",read_only=True)
 category_name=serializers.CharField(source="category.name",read_only=True)
 images=ProductImageSerializer(many=True,read_only=True)
 class Meta:model=Product;fields="__all__"
