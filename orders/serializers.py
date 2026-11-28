from rest_framework import serializers
from .models import Order,OrderItem
from accounts.models import ClientProfile,Address
from catalog.models import Product
class OrderLineInput(serializers.Serializer):
 product_id=serializers.IntegerField();quantity=serializers.IntegerField(min_value=1)
class OrderCreateSerializer(serializers.Serializer):
 address_id=serializers.IntegerField();items=OrderLineInput(many=True);customer_notes=serializers.CharField(required=False,allow_blank=True)
 def create(self,data):
  user=self.context["request"].user;p,_=ClientProfile.objects.get_or_create(user=user)
  address=Address.objects.get(pk=data["address_id"],client=p)
  order=Order.objects.create(client=p,delivery_address=address,customer_notes=data.get("customer_notes",""))
  total=0
  for line in data["items"]:
   product=Product.objects.get(pk=line["product_id"],is_active=True)
   if line["quantity"]<product.minimum_order_quantity:raise serializers.ValidationError(f"Minimum quantity for {product.name} is {product.minimum_order_quantity}.")
   amount=product.price_bif*line["quantity"];total+=amount
   OrderItem.objects.create(order=order,product=product,product_name=product.name,manufacturer_name=product.manufacturer.name,quantity=line["quantity"],unit_price=product.price_bif,total_price=amount)
  order.subtotal=total;order.total_amount=total+order.delivery_fee-order.discount;order.save();return order
class OrderItemSerializer(serializers.ModelSerializer):
 class Meta:model=OrderItem;fields="__all__"
class OrderSerializer(serializers.ModelSerializer):
 items=OrderItemSerializer(many=True,read_only=True)
 class Meta:model=Order;fields="__all__"
