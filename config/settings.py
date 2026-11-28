import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR/".env")
SECRET_KEY=os.getenv("DJANGO_SECRET_KEY","dev-key-change-me")
DEBUG=os.getenv("DJANGO_DEBUG","True").lower()=="true"
ALLOWED_HOSTS=[x.strip() for x in os.getenv("DJANGO_ALLOWED_HOSTS","localhost,127.0.0.1").split(",")]
INSTALLED_APPS=[
 "django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions",
 "django.contrib.messages","django.contrib.staticfiles","rest_framework","rest_framework.authtoken",
 "drf_spectacular","django_filters","accounts","catalog","orders","operations","website"]
MIDDLEWARE=["django.middleware.security.SecurityMiddleware","whitenoise.middleware.WhiteNoiseMiddleware",
 "django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware",
 "django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware",
 "django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF="config.urls"
TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],
 "APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.debug",
 "django.template.context_processors.request","django.contrib.auth.context_processors.auth",
 "django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION="config.wsgi.application"
DATABASE_URL=os.getenv("DATABASE_URL","")
if DATABASE_URL.startswith("postgres"):
 import urllib.parse
 p=urllib.parse.urlparse(DATABASE_URL)
 DATABASES={"default":{"ENGINE":"django.db.backends.postgresql","NAME":p.path.lstrip("/"),
 "USER":p.username,"PASSWORD":p.password,"HOST":p.hostname,"PORT":p.port or 5432}}
else: DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"db.sqlite3"}}
AUTH_USER_MODEL="accounts.User"
DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
LANGUAGE_CODE="en-us"; TIME_ZONE="Africa/Bujumbura"; USE_I18N=True; USE_TZ=True
STATIC_URL="static/"; STATIC_ROOT=BASE_DIR/"staticfiles"; MEDIA_URL="media/"; MEDIA_ROOT=BASE_DIR/"media"
PUBLIC_BASE_URL=os.getenv("PUBLIC_BASE_URL","http://127.0.0.1:8000")
GOOGLE_CLIENT_ID=os.getenv("GOOGLE_CLIENT_ID","")
FIREBASE_CREDENTIALS_PATH=os.getenv("FIREBASE_CREDENTIALS_PATH","")
EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend" if os.getenv("EMAIL_HOST") else "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST=os.getenv("EMAIL_HOST",""); EMAIL_PORT=int(os.getenv("EMAIL_PORT","587"))
EMAIL_HOST_USER=os.getenv("EMAIL_HOST_USER",""); EMAIL_HOST_PASSWORD=os.getenv("EMAIL_HOST_PASSWORD","")
EMAIL_USE_TLS=os.getenv("EMAIL_USE_TLS","True").lower()=="true"
DEFAULT_FROM_EMAIL=os.getenv("DEFAULT_FROM_EMAIL","Made in Burundi <noreply@example.com>")
REST_FRAMEWORK={"DEFAULT_SCHEMA_CLASS":"drf_spectacular.openapi.AutoSchema",
 "DEFAULT_AUTHENTICATION_CLASSES":["rest_framework.authentication.TokenAuthentication","rest_framework.authentication.SessionAuthentication"],
 "DEFAULT_PERMISSION_CLASSES":["rest_framework.permissions.AllowAny"],
 "DEFAULT_FILTER_BACKENDS":["django_filters.rest_framework.DjangoFilterBackend","rest_framework.filters.SearchFilter","rest_framework.filters.OrderingFilter"]}
SPECTACULAR_SETTINGS={"TITLE":"Made in Burundi Mobile API","DESCRIPTION":"Mobile API for customer, catalog and cash-on-delivery orders.","VERSION":"1.0.0"}

# Staff operations dashboard uses Django's secure staff login.
LOGIN_URL = '/admin/login/'
