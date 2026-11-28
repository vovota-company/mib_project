from django.contrib import admin
from .models import Order,OrderItem,Payment
class ItemInline(admin.TabularInline):
 model=OrderItem;extra=0;readonly_fields=("product_name","manufacturer_name","quantity","unit_price","total_price")
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
 list_display=("order_number","client","status","payment_status","total_amount","created_at")
 list_filter=("status","payment_status");search_fields=("order_number","client__user__email","client__user__phone_number");inlines=[ItemInline]
admin.site.register(Payment)
