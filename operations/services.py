import os
from django.conf import settings
from django.core.mail import send_mass_mail
from django.utils import timezone
def send_firebase_push(users,title,body,data=None):
 path=settings.FIREBASE_CREDENTIALS_PATH
 if not path or not os.path.isfile(path):return {"sent":0,"reason":"Firebase credentials not configured"}
 import firebase_admin
 from firebase_admin import credentials,messaging
 if not firebase_admin._apps:firebase_admin.initialize_app(credentials.Certificate(path))
 sent=0
 for token in users.exclude(firebase_token="").values_list("firebase_token",flat=True):
  try:messaging.send(messaging.Message(notification=messaging.Notification(title=title,body=body),data={k:str(v) for k,v in (data or {}).items()},token=token));sent+=1
  except Exception:pass
 return {"sent":sent}
def publish_announcement(item):
 from django.contrib.auth import get_user_model
 User=get_user_model();users=User.objects.filter(is_active=True)
 if item.send_email:
  msgs=[(item.title,item.message,settings.DEFAULT_FROM_EMAIL,[u.email]) for u in users.filter(email_notifications=True).exclude(email="")]
  if msgs:send_mass_mail(msgs,fail_silently=True)
 if item.send_push:send_firebase_push(users,item.title,item.message,{"announcement_id":item.pk})
 item.published=True;item.sent_at=timezone.now();item.save(update_fields=["published","sent_at"])
