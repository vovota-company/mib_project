import json, urllib.request
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from drf_spectacular.utils import extend_schema
from .models import ClientProfile,Address
from .serializers import ProfileSerializer,AddressSerializer,UserSerializer
User=get_user_model()
@extend_schema(tags=["Authentication"],request={"type":"object","properties":{"id_token":{"type":"string"}},"required":["id_token"]})
@api_view(["POST"])
@permission_classes([AllowAny])
def google_login(request):
 token=request.data.get("id_token")
 if not token: return Response({"detail":"id_token is required"},status=400)
 try:
  with urllib.request.urlopen("https://oauth2.googleapis.com/tokeninfo?id_token="+token,timeout=8) as r: data=json.loads(r.read())
  if settings.GOOGLE_CLIENT_ID and data.get("aud")!=settings.GOOGLE_CLIENT_ID: return Response({"detail":"Invalid token audience"},status=401)
  if data.get("email_verified")!="true" or not data.get("sub"): return Response({"detail":"Unverified Google account"},status=401)
  user,created=User.objects.get_or_create(email=data["email"],defaults={"username":data["email"],"google_id":data["sub"],"first_name":data.get("given_name",""),"last_name":data.get("family_name",""),"profile_picture":data.get("picture","")})
  if not user.google_id: user.google_id=data["sub"]; user.save(update_fields=["google_id"])
  ClientProfile.objects.get_or_create(user=user)
  auth,_=Token.objects.get_or_create(user=user)
  return Response({"token":auth.key,"user":UserSerializer(user).data})
 except Exception: return Response({"detail":"Google token verification failed"},status=401)
@api_view(["GET","PATCH"])
@permission_classes([IsAuthenticated])
def profile(request):
 p,_=ClientProfile.objects.get_or_create(user=request.user)
 if request.method=="PATCH":
  for f in ["phone_number","first_name","last_name"]:
   if f in request.data: setattr(request.user,f,request.data[f])
  request.user.save()
  for f in ["client_type","business_name","business_registration","tax_number"]:
   if f in request.data: setattr(p,f,request.data[f])
  p.save()
 return Response(ProfileSerializer(p).data)
class AddressViewSet(viewsets.ModelViewSet):
 serializer_class=AddressSerializer; permission_classes=[IsAuthenticated]
 def get_queryset(self):
  p,_=ClientProfile.objects.get_or_create(user=self.request.user); return Address.objects.filter(client=p)
 def perform_create(self,serializer):
  p,_=ClientProfile.objects.get_or_create(user=self.request.user); serializer.save(client=p)
