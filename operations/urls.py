from django.urls import path
from . import views

urlpatterns = [
    path('verify/<uuid:verification_id>/', views.verify_document, name='verify_document'),
    path('operations/', views.dashboard, name='operations_dashboard'),
    path('operations/orders/', views.order_list, name='operations_orders'),
    path('operations/orders/<int:pk>/', views.order_detail, name='operations_order_detail'),
    path('operations/orders/<int:pk>/status/', views.update_order_status, name='operations_update_order_status'),
    path('operations/orders/<int:pk>/documents/<str:document_type>/generate/', views.generate_order_document, name='operations_generate_document'),
    path('operations/orders/<int:pk>/documents/<uuid:document_id>/download/', views.download_order_document, name='operations_download_document'),
    path('operations/inventory/', views.inventory_list, name='operations_inventory'),
    path('operations/inventory/movement/', views.stock_movement_create, name='operations_stock_movement'),
]
