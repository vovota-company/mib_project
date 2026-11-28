import uuid
from django.db import models
from django.conf import settings
class Warehouse(models.Model):
 name=models.CharField(max_length=150);address=models.TextField(blank=True);phone=models.CharField(max_length=30,blank=True);is_active=models.BooleanField(default=True)
 def __str__(self):return self.name
class Inventory(models.Model):
 product=models.ForeignKey("catalog.Product",on_delete=models.CASCADE);warehouse=models.ForeignKey(Warehouse,on_delete=models.CASCADE)
 quantity_available=models.IntegerField(default=0);quantity_reserved=models.IntegerField(default=0)
 class Meta:unique_together=("product","warehouse")
 @property
 def available(self):return self.quantity_available-self.quantity_reserved
class StockMovement(models.Model):
 movement_type=models.CharField(max_length=20,choices=[("RECEIVE","Receive"),("RESERVE","Reserve"),("DISPATCH","Dispatch"),("RETURN","Return"),("ADJUSTMENT","Adjustment"),("DAMAGE","Damage")])
 product=models.ForeignKey("catalog.Product",on_delete=models.PROTECT);warehouse=models.ForeignKey(Warehouse,on_delete=models.PROTECT)
 quantity=models.IntegerField();note=models.TextField(blank=True);created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True);created_at=models.DateTimeField(auto_now_add=True)
class GeneratedDocument(models.Model):
 TYPES=[("PROFORMA","Proforma invoice"),("INVOICE","Invoice"),("WAYBILL","Waybill"),("POD","Proof of delivery"),("CASH_RECEIPT","Cash receipt"),("PICKUP_SLIP","Supplier pickup slip")]
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
 order=models.ForeignKey("orders.Order",on_delete=models.PROTECT,related_name="documents")
 document_type=models.CharField(max_length=20,choices=TYPES);document_number=models.CharField(max_length=60,unique=True,blank=True)
 verification_id=models.UUIDField(default=uuid.uuid4,unique=True,editable=False)
 qr_image=models.ImageField(upload_to="documents/qr/",blank=True,null=True);pdf=models.FileField(upload_to="documents/",blank=True)
 created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True);created_at=models.DateTimeField(auto_now_add=True)
 def save(self,*a,**kw):
  if not self.document_number:self.document_number=f"MIB-{self.document_type}-{uuid.uuid4().hex[:10].upper()}"
  super().save(*a,**kw)
class Announcement(models.Model):
 title=models.CharField(max_length=200);message=models.TextField();send_email=models.BooleanField(default=True);send_push=models.BooleanField(default=True)
 published=models.BooleanField(default=False);created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True)
 created_at=models.DateTimeField(auto_now_add=True);sent_at=models.DateTimeField(null=True,blank=True)
 def __str__(self):return self.title
