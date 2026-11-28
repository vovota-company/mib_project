from django.contrib import admin,messages
from .models import Warehouse,Inventory,StockMovement,GeneratedDocument,Announcement
from .services import publish_announcement
admin.site.register([Warehouse,Inventory,StockMovement])
@admin.register(GeneratedDocument)
class DocumentAdmin(admin.ModelAdmin):
 list_display=("document_number","document_type","order","created_at")
 readonly_fields=("document_number","verification_id","created_at")
@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
 list_display=("title","published","created_at")
 actions=["publish_selected"]
 @admin.action(description="Publish and send email / Firebase push")
 def publish_selected(self,request,queryset):
  for a in queryset.filter(published=False):publish_announcement(a)
  self.message_user(request,"Announcement dispatch attempted; check email and Firebase configuration.",messages.SUCCESS)
