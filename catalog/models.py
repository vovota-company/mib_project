from django.db import models
from django.utils.text import slugify
class Manufacturer(models.Model):
 name=models.CharField(max_length=200); slug=models.SlugField(unique=True,blank=True)
 description=models.TextField(blank=True); logo=models.ImageField(upload_to="manufacturers/",blank=True,null=True)
 location=models.CharField(max_length=200,blank=True); phone=models.CharField(max_length=30,blank=True)
 email=models.EmailField(blank=True); sector=models.CharField(max_length=120,blank=True)
 certifications=models.CharField(max_length=255,blank=True); is_verified=models.BooleanField(default=False)
 is_active=models.BooleanField(default=True)
 def save(self,*a,**kw):
  if not self.slug:self.slug=slugify(self.name)
  super().save(*a,**kw)
 def __str__(self):return self.name
class Category(models.Model):
 name=models.CharField(max_length=120); slug=models.SlugField(unique=True,blank=True); description=models.TextField(blank=True)
 def save(self,*a,**kw):
  if not self.slug:self.slug=slugify(self.name)
  super().save(*a,**kw)
 def __str__(self):return self.name
class Product(models.Model):
 manufacturer=models.ForeignKey(Manufacturer,on_delete=models.PROTECT,related_name="products")
 category=models.ForeignKey(Category,on_delete=models.PROTECT,related_name="products")
 name=models.CharField(max_length=200); slug=models.SlugField(unique=True,blank=True); sku=models.CharField(max_length=80,unique=True)
 description=models.TextField(blank=True); unit=models.CharField(max_length=30,default="piece")
 minimum_order_quantity=models.PositiveIntegerField(default=1); price_bif=models.DecimalField(max_digits=14,decimal_places=2)
 image=models.ImageField(upload_to="products/",blank=True,null=True); is_featured=models.BooleanField(default=False); is_active=models.BooleanField(default=True)
 created_at=models.DateTimeField(auto_now_add=True)
 def save(self,*a,**kw):
  if not self.slug:self.slug=slugify(self.name)
  super().save(*a,**kw)
 def __str__(self):return self.name
class ProductImage(models.Model):
 product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name="images")
 image=models.ImageField(upload_to="products/gallery/"); is_primary=models.BooleanField(default=False)
