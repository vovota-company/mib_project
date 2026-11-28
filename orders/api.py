from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from accounts.models import ClientProfile
from .models import Order
from .serializers import OrderCreateSerializer,OrderSerializer
class OrderListCreate(generics.ListCreateAPIView):
 permission_classes=[IsAuthenticated]
 def get_queryset(self):
  p,_=ClientProfile.objects.get_or_create(user=self.request.user);return Order.objects.filter(client=p).prefetch_related("items").order_by("-created_at")
 def get_serializer_class(self):return OrderCreateSerializer if self.request.method=="POST" else OrderSerializer
class OrderDetail(generics.RetrieveAPIView):
 serializer_class=OrderSerializer;permission_classes=[IsAuthenticated]
 def get_queryset(self):
  p,_=ClientProfile.objects.get_or_create(user=self.request.user);return Order.objects.filter(client=p).prefetch_related("items")
