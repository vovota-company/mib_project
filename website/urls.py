from django.urls import path
from . import views
urlpatterns=[path("",views.home,name="home"),path("manufacturers/<slug:slug>/",views.manufacturer_detail,name="manufacturer_detail"),
 path("products/<slug:slug>/",views.product_detail,name="product_detail"),path("contact/",views.info,{"page":"contact"}),
 path("privacy/",views.info,{"page":"privacy"}),path("terms/",views.info,{"page":"terms"})]
