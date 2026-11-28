import uuid
from django.db import models
from accounts.models import ClientProfile,Address
class Order(models.Model):
 STATUS=[("PENDING","Pending"),("CONFIRMED","Confirmed"),("PROCESSING","Processing"),("READY","Ready"),("OUT_FOR_DELIVERY","Out for delivery"),("DELIVERED","Delivered"),("CANCELLED","Cancelled")]
 order_number=models.CharField(max_length=40,unique=True,blank=True)
 client=models.ForeignKey(ClientProfile,on_delete=models.PROTECT,related_name="orders")
 delivery_address=models.ForeignKey(Address,on_delete=models.PROTECT)
 subtotal=models.DecimalField(max_digits=14,decimal_places=2,default=0);delivery_fee=models.DecimalField(max_digits=14,decimal_places=2,default=0)
 discount=models.DecimalField(max_digits=14,decimal_places=2,default=0);total_amount=models.DecimalField(max_digits=14,decimal_places=2,default=0)
 payment_method=models.CharField(max_length=30,default="CASH_ON_DELIVERY");payment_status=models.CharField(max_length=20,default="UNPAID")
 status=models.CharField(max_length=30,choices=STATUS,default="PENDING");customer_notes=models.TextField(blank=True);created_at=models.DateTimeField(auto_now_add=True)
 def save(self,*a,**kw):
  if not self.order_number:self.order_number="MIB-"+uuid.uuid4().hex[:10].upper()
  super().save(*a,**kw)
 def __str__(self):return self.order_number
class OrderItem(models.Model):
 order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name="items");product=models.ForeignKey("catalog.Product",on_delete=models.PROTECT)
 product_name=models.CharField(max_length=200);manufacturer_name=models.CharField(max_length=200)
 quantity=models.PositiveIntegerField();unit_price=models.DecimalField(max_digits=14,decimal_places=2);total_price=models.DecimalField(max_digits=14,decimal_places=2)
class Payment(models.Model):
 order=models.ForeignKey(Order,on_delete=models.PROTECT,related_name="payments")
 amount=models.DecimalField(max_digits=14,decimal_places=2);method=models.CharField(max_length=30,default="CASH")
 reference=models.CharField(max_length=80,unique=True,blank=True);received_by=models.CharField(max_length=150,blank=True);received_at=models.DateTimeField(auto_now_add=True)
 def save(self,*a,**kw):
  if not self.reference:self.reference="RCPT-"+uuid.uuid4().hex[:10].upper()
  super().save(*a,**kw)
