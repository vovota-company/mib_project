# Mobile API examples
Google login: `POST /api/auth/google/` with `{"id_token":"GOOGLE_ID_TOKEN"}`.
Update phone: `PATCH /api/profile/` with `{"phone_number":"+257XXXXXXXX"}`.
Use `Authorization: Token YOUR_TOKEN` for authenticated endpoints.
Place a multi-manufacturer order using `POST /api/orders/`:
```json
{"address_id":1,"items":[{"product_id":1,"quantity":4},{"product_id":7,"quantity":2}],"customer_notes":"Call on arrival"}
```
Swagger UI: `/api/docs/`.
