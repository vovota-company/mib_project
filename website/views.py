from django.shortcuts import render,get_object_or_404
from catalog.models import Manufacturer,Product,Category
def home(request):
 q=request.GET.get("q","")
 ms=Manufacturer.objects.filter(is_active=True);ps=Product.objects.filter(is_active=True,is_featured=True).select_related("manufacturer","category")
 if q:ms=ms.filter(name__icontains=q);ps=Product.objects.filter(is_active=True,name__icontains=q).select_related("manufacturer","category")
 return render(request,"website/home.html",{"query":q,"manufacturers":ms[:6],"products":ps[:6],"manufacturer_count":Manufacturer.objects.filter(is_active=True).count(),"product_count":Product.objects.filter(is_active=True).count(),"sector_count":Category.objects.count()})
def manufacturer_detail(request,slug):
 m=get_object_or_404(Manufacturer,is_active=True,slug=slug);return render(request,"website/manufacturer.html",{"m":m,"products":m.products.filter(is_active=True)})
def product_detail(request,slug):
 p=get_object_or_404(Product,is_active=True,slug=slug);return render(request,"website/product.html",{"p":p})
def info(request,page):
 copy={"contact":"Contact Made in Burundi for product, distribution and partnership enquiries. Add your official telephone, WhatsApp and email before launch.","privacy":"Replace this starter text with your approved privacy policy, including data collected, purposes, retention, security and customer rights.","terms":"Replace this starter text with approved terms covering orders, cash on delivery, delivery, cancellation, returns and website use."}
 title={"contact":"Contact","privacy":"Privacy Policy","terms":"Terms and Conditions"}[page]
 return render(request,"website/info.html",{"title":title,"body":copy[page]})
