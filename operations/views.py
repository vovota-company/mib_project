from decimal import Decimal, InvalidOperation
from io import BytesIO
from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import FileResponse, Http404
from django.urls import reverse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count, Q, F
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from orders.models import Order, Payment
from catalog.models import Product, Manufacturer
from accounts.models import ClientProfile
from .models import GeneratedDocument, Inventory, StockMovement, Warehouse

staff_required = user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url='/admin/login/')

@login_required
@staff_required
def dashboard(request):
    today = timezone.localdate()
    orders = Order.objects.select_related('client__user', 'delivery_address').prefetch_related('items')
    today_orders = orders.filter(created_at__date=today)
    status_counts = {key: orders.filter(status=key).count() for key, _ in Order.STATUS}
    recent_orders = orders.order_by('-created_at')[:8]
    low_stock = Inventory.objects.select_related('product', 'warehouse').filter(quantity_available__lte=F('quantity_reserved') + 5).order_by('quantity_available')[:8]
    sales_today = today_orders.exclude(status='CANCELLED').aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    unpaid = orders.exclude(status='CANCELLED').filter(payment_status__in=['UNPAID', 'PENDING']).aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    context = {
        'today': today, 'orders_today': today_orders.count(), 'pending': status_counts.get('PENDING', 0),
        'processing': status_counts.get('PROCESSING', 0) + status_counts.get('CONFIRMED', 0),
        'ready': status_counts.get('READY', 0), 'out_for_delivery': status_counts.get('OUT_FOR_DELIVERY', 0),
        'delivered': status_counts.get('DELIVERED', 0), 'sales_today': sales_today, 'unpaid': unpaid,
        'total_orders': orders.count(), 'customers': ClientProfile.objects.count(),
        'products': Product.objects.count(), 'manufacturers': Manufacturer.objects.count(),
        'recent_orders': recent_orders, 'low_stock': low_stock,
        'status_labels': [label for key, label in Order.STATUS],
        'status_values': [status_counts.get(key, 0) for key, label in Order.STATUS],
    }
    return render(request, 'operations/dashboard.html', context)

@login_required
@staff_required
def order_list(request):
    qs = Order.objects.select_related('client__user', 'delivery_address').order_by('-created_at')
    status = request.GET.get('status', '')
    search = request.GET.get('q', '').strip()
    if status: qs = qs.filter(status=status)
    if search: qs = qs.filter(Q(order_number__icontains=search) | Q(client__user__first_name__icontains=search) | Q(client__user__last_name__icontains=search) | Q(client__user__phone_number__icontains=search) | Q(client__user__email__icontains=search))
    return render(request, 'operations/orders.html', {'orders': qs[:200], 'statuses': Order.STATUS, 'selected_status': status, 'q': search})

@login_required
@staff_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related('client__user', 'delivery_address').prefetch_related('items', 'payments', 'documents'), pk=pk)
    return render(request, 'operations/order_detail.html', {'order': order, 'statuses': Order.STATUS, 'document_types': GeneratedDocument.TYPES})


@login_required
@staff_required
@require_POST
def generate_order_document(request, pk, document_type):
    """Create and persist a PDF/QR document for one order."""
    from django.template.defaultfilters import slugify
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as PDFImage,
    )
    import qrcode
    from xml.sax.saxutils import escape

    valid_types = dict(GeneratedDocument.TYPES)
    if document_type not in valid_types:
        messages.error(request, "Unknown document type.")
        return redirect('operations_order_detail', pk=pk)

    order = get_object_or_404(
        Order.objects.select_related('client__user', 'delivery_address')
        .prefetch_related('items', 'payments'),
        pk=pk,
    )
    doc = GeneratedDocument.objects.create(
        order=order, document_type=document_type, created_by=request.user
    )
    verify_url = request.build_absolute_uri(
        reverse('verify_document', kwargs={'verification_id': doc.verification_id})
    )

    # Make the QR PNG once, store it on the document, and embed the same image in the PDF.
    qr_buffer = BytesIO()
    qr = qrcode.QRCode(box_size=7, border=2)
    qr.add_data(verify_url)
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(qr_buffer, format="PNG")
    qr_bytes = qr_buffer.getvalue()
    doc.qr_image.save(
        f"{doc.document_number}-qr.png", ContentFile(qr_bytes), save=False
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="MIBBrand", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=19, leading=22, textColor=colors.HexColor("#0E7A25"),
        alignment=TA_CENTER, spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="MIBSub", parent=styles["Normal"], fontSize=8, leading=10,
        alignment=TA_CENTER, textColor=colors.HexColor("#CE1126"),
    ))
    styles.add(ParagraphStyle(
        name="MIBSection", parent=styles["Heading2"], fontSize=11, leading=14,
        textColor=colors.HexColor("#0E7A25"), spaceBefore=10, spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="MIBSmall", parent=styles["Normal"], fontSize=8, leading=11,
    ))
    styles.add(ParagraphStyle(
        name="MIBRight", parent=styles["Normal"], alignment=TA_RIGHT, fontSize=9,
    ))

    buffer = BytesIO()
    pdf = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=17*mm, leftMargin=17*mm,
        topMargin=14*mm, bottomMargin=16*mm,
        title=f"{valid_types[document_type]} {doc.document_number}",
        author="Made in Burundi",
    )
    story = [
        Paragraph("MADE IN BURUNDI", styles["MIBBrand"]),
        Paragraph("★  BURUNDIAN PRODUCTS  ★", styles["MIBSub"]),
        Spacer(1, 8),
    ]
    meta = [
        [Paragraph(f"<b>{valid_types[document_type].upper()}</b>", styles["Normal"]),
         Paragraph(f"<b>Document No:</b> {doc.document_number}<br/><b>Order:</b> {order.order_number}<br/><b>Date:</b> {timezone.localtime(doc.created_at).strftime('%d %b %Y %H:%M')}", styles["MIBSmall"])],
    ]
    meta_table = Table(meta, colWidths=[85*mm, 90*mm])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#F1F6F1")),
        ("BOX", (0,0), (-1,-1), .6, colors.HexColor("#D5E1D5")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 9),
        ("RIGHTPADDING", (0,0), (-1,-1), 9),
        ("TOPPADDING", (0,0), (-1,-1), 9),
        ("BOTTOMPADDING", (0,0), (-1,-1), 9),
    ]))
    story += [meta_table, Paragraph("Customer & delivery information", styles["MIBSection"])]

    user = order.client.user
    address = order.delivery_address
    customer_name = user.get_full_name() or getattr(user, "email", "") or str(user)
    address_lines = [
        getattr(address, "recipient_name", ""),
        getattr(address, "phone_number", ""),
        ", ".join(x for x in [
            getattr(address, "colline", ""), getattr(address, "zone", ""),
            getattr(address, "commune", ""), getattr(address, "province", ""),
        ] if x),
        getattr(address, "details", ""),
    ]
    info_rows = [
        ["Customer", customer_name, "Phone", getattr(user, "phone_number", "")],
        ["Email", getattr(user, "email", ""), "Delivery to", Paragraph("<br/>".join(escape(x) for x in address_lines if x), styles["MIBSmall"])],
        ["Payment", f"{order.payment_method} / {order.payment_status}", "Order status", order.get_status_display()],
    ]
    info = Table(info_rows, colWidths=[23*mm, 65*mm, 24*mm, 63*mm])
    info.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#D9DED9")),
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#F4F7F4")),
        ("BACKGROUND", (2,0), (2,-1), colors.HexColor("#F4F7F4")),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME", (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 7.5),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story += [info, Paragraph("Products", styles["MIBSection"])]

    rows = [["Product", "Manufacturer", "Qty", "Unit price (BIF)", "Total (BIF)"]]
    for item in order.items.all():
        rows.append([
            Paragraph(escape(str(item.product_name)), styles["MIBSmall"]),
            Paragraph(escape(str(item.manufacturer_name)), styles["MIBSmall"]),
            str(item.quantity), f"{item.unit_price:,.2f}", f"{item.total_price:,.2f}",
        ])
    products = Table(rows, colWidths=[55*mm, 42*mm, 13*mm, 31*mm, 34*mm], repeatRows=1)
    products.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0E7A25")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#D9DED9")),
        ("ALIGN", (2,1), (-1,-1), "RIGHT"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F7FAF7")]),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story += [products, Spacer(1, 8)]

    totals = [
        ["Subtotal", f"{order.subtotal:,.2f} BIF"],
        ["Discount", f"{order.discount:,.2f} BIF"],
        ["Delivery fee", f"{order.delivery_fee:,.2f} BIF"],
        ["TOTAL", f"{order.total_amount:,.2f} BIF"],
    ]
    total_table = Table(totals, colWidths=[38*mm, 42*mm], hAlign="RIGHT")
    total_table.setStyle(TableStyle([
        ("ALIGN", (1,0), (1,-1), "RIGHT"),
        ("FONTNAME", (0,0), (-1,-2), "Helvetica"),
        ("FONTNAME", (0,-1), (-1,-1), "Helvetica-Bold"),
        ("LINEABOVE", (0,-1), (-1,-1), 1, colors.HexColor("#0E7A25")),
        ("FONTSIZE", (0,0), (-1,-1), 8.5),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    story.append(total_table)

    if document_type == "CASH_RECEIPT":
        story.append(Paragraph("Payment receipt details", styles["MIBSection"]))
        pay_rows = [["Date", "Method", "Reference", "Amount (BIF)"]]
        for payment in order.payments.all():
            pay_rows.append([
                timezone.localtime(payment.received_at).strftime("%d %b %Y %H:%M"),
                str(payment.method), str(payment.reference), f"{payment.amount:,.2f}",
            ])
        if len(pay_rows) == 1:
            pay_rows.append(["No payment recorded", "", "", ""])
        pay_table = Table(pay_rows, colWidths=[40*mm, 35*mm, 55*mm, 40*mm])
        pay_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#0E7A25")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#D9DED9")),
            ("FONTSIZE", (0,0), (-1,-1), 7.5),
            ("ALIGN", (-1,0), (-1,-1), "RIGHT"),
        ]))
        story += [pay_table, Paragraph("This receipt records the payment entries listed above.", styles["MIBSmall"])]
    elif document_type == "POD":
        story += [
            Paragraph("Proof of delivery", styles["MIBSection"]),
            Paragraph("Received by: ______________________________________________", styles["Normal"]),
            Spacer(1, 10),
            Paragraph("Signature: __________________________  Date & time: __________________________", styles["Normal"]),
            Spacer(1, 8),
            Paragraph("Delivery notes: ______________________________________________________________", styles["Normal"]),
        ]
    elif document_type == "WAYBILL":
        story += [
            Paragraph("Dispatch information", styles["MIBSection"]),
            Paragraph("Carrier / driver: __________________________________  Vehicle: ___________________", styles["Normal"]),
            Spacer(1, 8),
            Paragraph("Dispatch date: __________________________  Received by: ______________________", styles["Normal"]),
        ]
    elif document_type == "PICKUP_SLIP":
        story += [
            Paragraph("Supplier pickup", styles["MIBSection"]),
            Paragraph("Supplier / manufacturer: _________________________________________________", styles["Normal"]),
            Spacer(1, 8),
            Paragraph("Collected by: ______________________________  Phone: ________________________", styles["Normal"]),
            Spacer(1, 8),
            Paragraph("Pickup date: ______________________________  Signature: ______________________", styles["Normal"]),
        ]

    qr_flowable = PDFImage(BytesIO(qr_bytes), width=27*mm, height=27*mm)
    verify_block = Table([[
        qr_flowable,
        Paragraph(
            f"<b>Document verification</b><br/>Scan the QR code or visit:<br/>{escape(verify_url)}"
            f"<br/><br/><font size='7'>This page confirms that this document reference exists.</font>",
            styles["MIBSmall"],
        ),
    ]], colWidths=[32*mm, 143*mm])
    verify_block.setStyle(TableStyle([
        ("LINEABOVE", (0,0), (-1,-1), .7, colors.HexColor("#0E7A25")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 8),
    ]))
    story += [Spacer(1, 15), verify_block]

    try:
        pdf.build(story)
        doc.pdf.save(
            f"{doc.document_number}.pdf",
            ContentFile(buffer.getvalue()),
            save=False,
        )
        doc.save(update_fields=["qr_image", "pdf"])
    except Exception:
        doc.delete()
        raise

    messages.success(request, f"{valid_types[document_type]} generated successfully.")
    return redirect('operations_order_detail', pk=pk)


@login_required
@staff_required
def download_order_document(request, pk, document_id):
    doc = get_object_or_404(GeneratedDocument, pk=document_id, order_id=pk)
    if not doc.pdf:
        raise Http404("PDF file not found.")
    response = FileResponse(doc.pdf.open("rb"), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{doc.document_number}.pdf"'
    return response

@login_required
@staff_required
@require_POST
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')
    if new_status not in dict(Order.STATUS):
        messages.error(request, 'Invalid order status.')
    else:
        order.status = new_status
        order.save(update_fields=['status'])
        messages.success(request, f'{order.order_number} updated to {order.get_status_display()}.')
    return redirect('operations_order_detail', pk=pk)

@login_required
@staff_required
def inventory_list(request):
    items = Inventory.objects.select_related('product', 'warehouse').order_by('product__name')
    search = request.GET.get('q', '').strip()
    if search: items = items.filter(Q(product__name__icontains=search) | Q(product__sku__icontains=search) | Q(warehouse__name__icontains=search))
    return render(request, 'operations/inventory.html', {'items': items, 'warehouses': Warehouse.objects.filter(is_active=True), 'products': Product.objects.filter(is_active=True), 'q': search})

@login_required
@staff_required
@require_POST
def stock_movement_create(request):
    try:
        product = get_object_or_404(Product, pk=request.POST.get('product'))
        warehouse = get_object_or_404(Warehouse, pk=request.POST.get('warehouse'))
        qty = int(request.POST.get('quantity', '0'))
        movement_type = request.POST.get('movement_type', 'RECEIVE')
        if qty <= 0 or movement_type not in dict(StockMovement._meta.get_field('movement_type').choices):
            raise ValueError('Enter a positive quantity and valid movement type.')
        inv, _ = Inventory.objects.get_or_create(product=product, warehouse=warehouse)
        if movement_type in ('RECEIVE', 'RETURN'):
            inv.quantity_available += qty
        elif movement_type in ('DISPATCH', 'DAMAGE'):
            if inv.available < qty: raise ValueError('Not enough available stock for this movement.')
            inv.quantity_available -= qty
        elif movement_type == 'ADJUSTMENT':
            inv.quantity_available = qty
        inv.save()
        StockMovement.objects.create(product=product, warehouse=warehouse, quantity=qty, movement_type=movement_type, note=request.POST.get('note', ''), created_by=request.user)
        messages.success(request, 'Stock movement recorded.')
    except (ValueError, InvalidOperation) as exc:
        messages.error(request, str(exc))
    return redirect('operations_inventory')

def verify_document(request, verification_id):
    doc = get_object_or_404(GeneratedDocument.objects.select_related('order'), verification_id=verification_id)
    return render(request, 'documents/verify.html', {'doc': doc})
