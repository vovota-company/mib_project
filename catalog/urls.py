from django.urls import path,include
from rest_framework import viewsets
from rest_framework.routers import DefaultRouter
from rest_framework.permissions import AllowAny
from .models import Manufacturer,Category,Product
from .serializers import ManufacturerSerializer,CategorySerializer,ProductSerializer
class PublicReadOnly(viewsets.ReadOnlyModelViewSet):
 permission_classes=[AllowAny]
class ManufacturerViewSet(PublicReadOnly):
 queryset=Manufacturer.objects.filter(is_active=True);serializer_class=ManufacturerSerializer;lookup_field="slug";search_fields=["name","description","sector"]
class CategoryViewSet(PublicReadOnly):
 queryset=Category.objects.all();serializer_class=CategorySerializer
class ProductViewSet(PublicReadOnly):
 queryset=Product.objects.filter(is_active=True).select_related("manufacturer","category");serializer_class=ProductSerializer;lookup_field="slug"
 search_fields=["name","description","manufacturer__name"];filterset_fields=["category","manufacturer","is_featured"];ordering_fields=["price_bif","created_at"]
r=DefaultRouter();r.register("manufacturers",ManufacturerViewSet);r.register("categories",CategoryViewSet);r.register("products",ProductViewSet)
urlpatterns=[path("",include(r.urls))]
