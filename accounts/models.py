from django.db import models
from django.contrib.auth.models import AbstractUser
class User(AbstractUser):
 email=models.EmailField(unique=True)
 phone_number=models.CharField(max_length=30,blank=True)
 google_id=models.CharField(max_length=255,unique=True,null=True,blank=True)
 profile_picture=models.URLField(blank=True)
 firebase_token=models.TextField(blank=True)
 email_notifications=models.BooleanField(default=True)
 USERNAME_FIELD="email"
 REQUIRED_FIELDS=["username"]
class ClientProfile(models.Model):
 user=models.OneToOneField("accounts.User",on_delete=models.CASCADE,related_name="client_profile")
 client_type=models.CharField(max_length=20,choices=[("INDIVIDUAL","Individual"),("BUSINESS","Business")],default="INDIVIDUAL")
 business_name=models.CharField(max_length=200,blank=True)
 business_registration=models.CharField(max_length=100,blank=True)
 tax_number=models.CharField(max_length=100,blank=True)
 created_at=models.DateTimeField(auto_now_add=True)
class Address(models.Model):
 client=models.ForeignKey(ClientProfile,on_delete=models.CASCADE,related_name="addresses")
 label=models.CharField(max_length=80,default="Delivery")
 recipient_name=models.CharField(max_length=150)
 phone_number=models.CharField(max_length=30)
 province=models.CharField(max_length=100); commune=models.CharField(max_length=100)
 zone=models.CharField(max_length=100,blank=True); colline=models.CharField(max_length=100,blank=True)
 details=models.TextField(blank=True); is_default=models.BooleanField(default=False)
