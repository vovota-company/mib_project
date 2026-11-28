from rest_framework import serializers
from .models import User,ClientProfile,Address
class UserSerializer(serializers.ModelSerializer):
 class Meta: model=User; fields=["id","email","first_name","last_name","phone_number","profile_picture"]
class ProfileSerializer(serializers.ModelSerializer):
 user=UserSerializer(read_only=True)
 class Meta: model=ClientProfile; fields=["id","user","client_type","business_name","business_registration","tax_number"]
class AddressSerializer(serializers.ModelSerializer):
 class Meta: model=Address; exclude=["client"]
