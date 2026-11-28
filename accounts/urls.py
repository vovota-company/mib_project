from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .api import google_login,profile,AddressViewSet
r=DefaultRouter(); r.register("addresses",AddressViewSet,basename="address")
urlpatterns=[path("auth/google/",google_login),path("profile/",profile)]+r.urls
