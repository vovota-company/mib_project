# Made in Burundi – Django starter

Starter implementation organized into the requested three parts:
1. **Mobile API:** Google ID-token login, client profile with phone number, addresses, product/category/manufacturer browsing, and multi-item orders.
2. **Django operations:** private Django Admin, order/payment records, stock models, generated-document registry, email/Firebase announcement dispatch.
3. **Official website:** public landing page based on the supplied HTML reference, dynamic featured manufacturers/products, manufacturer and product detail pages, Contact, Privacy and Terms pages.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations accounts catalog orders operations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
SQLite is used by default for local development. Configure `DATABASE_URL` for PostgreSQL. Use a strong secret key and `DJANGO_DEBUG=False` in production.

## URLs
- Public website: `/`
- Operations dashboard (staff/superusers): `/operations/`
- Order workspace: `/operations/orders/`
- Inventory workspace: `/operations/inventory/`
- Technical Django Admin: `/admin/`
- Swagger UI: `/api/docs/`
- OpenAPI schema: `/api/schema/`
- ReDoc: `/api/redoc/`
- Document verification: `/verify/<verification_uuid>/`

## Daily operations dashboard
Sign in with a Django staff or superuser account at `/admin/login/`, then open `/operations/`.
The dashboard provides daily order and sales figures, unpaid order value, order status totals, recent orders, low-stock alerts, order search/filter/detail pages, status updates, customer call/WhatsApp/email shortcuts, inventory visibility, and stock movement entry. Product, manufacturer, customer, document and announcement administration links remain available through Django Admin. Create warehouses and products in Django Admin before recording inventory movements. The dashboard is a staff workspace; it does not replace `/admin/`.

## Mobile API
| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/google/` | Google login; body `{"id_token":"..."}` |
| GET/PATCH | `/api/profile/` | Read/update profile and phone |
| GET/POST | `/api/addresses/` | Customer addresses |
| GET | `/api/manufacturers/` | Manufacturer directory |
| GET | `/api/manufacturers/{slug}/` | Manufacturer details |
| GET | `/api/categories/` | Categories |
| GET | `/api/products/` | Product browse/search/filter |
| GET | `/api/products/{slug}/` | Product details |
| GET/POST | `/api/orders/` | List/place order |
| GET | `/api/orders/{id}/` | Order detail |

Authenticated calls use `Authorization: Token <token>`. Swagger includes serializer-based request schemas and catalog search/filter parameters.

Example order body:
```json
{
  "address_id": 1,
  "customer_notes": "Call before delivery",
  "items": [
    {"product_id": 3, "quantity": 5},
    {"product_id": 8, "quantity": 2}
  ]
}
```
The API snapshots product/manufacturer names and price at purchase. Orders default to `CASH_ON_DELIVERY` and `UNPAID`.

## Google authentication
Set `GOOGLE_CLIENT_ID`. The mobile app obtains a Google ID token using the native Google Sign-In SDK and posts it to `/api/auth/google/`. The backend validates the token with Google's tokeninfo endpoint and issues a DRF token. For production, use a maintained Google token verification library and strict issuer, audience, expiry validation.

## Firebase notifications
Set `FIREBASE_CREDENTIALS_PATH` to a Firebase Admin SDK service-account JSON file stored securely on the server. Each authenticated user's `firebase_token` field stores their FCM device token. Add a production device-token registration endpoint and rotate/remove expired tokens. Never include service-account credentials in the mobile app or repository.

## Email broadcast
Configure SMTP variables in `.env`. In Django Admin, create an Announcement and use the “Publish and send email / Firebase push” action. It sends email to active users with email notifications enabled and push messages to users with FCM tokens. For production, add Celery/background jobs, delivery logs, unsubscribe/preferences and rate limiting.

## Document numbers, PDF generation and QR verification
From each order's staff operations detail page, use **Generate order documents** to create a Proforma Invoice, Invoice, Waybill, Proof of Delivery, Cash Receipt, or Supplier Pickup Slip. Each generated PDF is stored against its order in `GeneratedDocument.pdf`, receives a unique document number, and contains order/customer/product totals, a QR code, and a public verification URL. The QR PNG is also stored in `GeneratedDocument.qr_image`. Staff can download previously generated PDFs from the same order page. The public verification route is `/verify/<uuid>/`; it confirms that the document reference exists and deliberately avoids exposing customer phone, email and street-level address. PDF rendering uses ReportLab; install it with the other dependencies in `requirements.txt`.

## Branding and website
The website reproduces the supplied reference's clean white/green/red design, logo treatment, hero/search, manufacturer and product sections, stats, and footer. Contact, Privacy and Terms pages are included. Replace placeholder contact details and legal text with approved company information before launch.
The document HTML uses a compact text/star logo recreation. For pixel-identical output, convert the supplied HTML logo into a standalone SVG and embed that SVG in the PDF template.

## Production checklist
- Add role-based permissions for operations staff and document generation.
- Add transactional order creation, stock reservation/deduction and inventory audit logic.
- Validate stock, quantities, delivery pricing and customer address server-side.
- Add document generation/PDF and QR embedding as described above.
- Add email and push delivery logs, retry strategy and Celery.
- Configure HTTPS, secure cookies, CORS, backups, monitoring and production static/media storage.
- Replace privacy/terms placeholder copy with reviewed legal text.
