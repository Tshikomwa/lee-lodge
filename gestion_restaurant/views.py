from django.shortcuts import render

# Create your views here.
# views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import Vente
from .forms import VenteForm

# CREATE
def vente_create(request):
    form = VenteForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('gestion_restaurant:vente_list')
    return render(request, 'ventes/vente_form.html', {'form': form})


# LIST
def vente_list(request):
    ventes = Vente.objects.all().order_by('-date')
    return render(request, 'ventes/vente_list.html', {'ventes': ventes})


# DETAIL
def vente_detail(request, pk):
    vente = get_object_or_404(Vente, pk=pk)
    return render(request, 'ventes/vente_detail.html', {'vente': vente})


# DELETE
def vente_delete(request, pk):
    vente = get_object_or_404(Vente, pk=pk)
    if request.method == 'POST':
        vente.delete()
        return redirect('gestion_restaurant:vente_list')
    return render(request, 'ventes/vente_confirm_delete.html', {'vente': vente})


from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import mm
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
import qrcode
from django.contrib.staticfiles import finders


def vente_detail_pdf(request, vente_id):
    vente = Vente.objects.filter(pk=vente_id).first()
    if not vente:
        return HttpResponse("Vente introuvable.", status=404)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="vente_{vente_id}.pdf"'

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=(80 * mm, 220 * mm),
        rightMargin=5, leftMargin=5,
        topMargin=5, bottomMargin=5
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CenterTitle', alignment=TA_CENTER, fontSize=14, spaceAfter=4))
    styles.add(ParagraphStyle(name='CenterSmall', alignment=TA_CENTER, fontSize=10, spaceAfter=3))
    styles.add(ParagraphStyle(name='NormalSmall', fontSize=10, spaceAfter=2))

    elements = []

    # LOGO
    logo_path = finders.find('images/logo.png')
    if logo_path:
        elements.append(Image(logo_path, width=60*mm, height=30*mm))
        elements.append(Spacer(1, 2))

    # ===== HEADER =====
    elements.append(Paragraph("<b>LEE LODGE</b>", styles['CenterTitle']))
    elements.append(Paragraph("DÉTAIL DE LA VENTE", styles['CenterSmall']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("**********************************", styles['CenterSmall']))
    elements.append(Spacer(1, 3))

    # ===== INFOS VENTE =====
    elements.append(Paragraph(f"Client : {vente.nom_client}", styles['NormalSmall']))
    elements.append(Paragraph(f"Article : {vente.article}", styles['NormalSmall']))
    quantite_str = vente.nombre if vente.nombre else "—"
    elements.append(Paragraph(f"Quantité : {quantite_str}", styles['NormalSmall']))
    elements.append(Paragraph(f"Prix : {vente.prix} FC", styles['NormalSmall']))
    elements.append(Paragraph(f"Date : {vente.date.strftime('%d/%m/%Y')}", styles['NormalSmall']))

    elements.append(Spacer(1, 3))
    elements.append(Paragraph("**********************************", styles['CenterSmall']))
    elements.append(Spacer(1, 3))

    # ===== QR CODE =====
    qr_text = (
        f"LEE LODGE\n"
        f"Détail de la vente\n"
        f"Client : {vente.nom_client}\n"
        f"Article : {vente.article}\n"
        f"Quantité : {quantite_str}\n"
        f"Prix : {vente.prix} FC\n"
        f"Date : {vente.date.strftime('%d/%m/%Y')}"
    )
    qr_img = qrcode.make(qr_text)
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)
    elements.append(Image(qr_buffer, width=30*mm, height=30*mm))
    elements.append(Spacer(1, 4))

    # ===== SIGNATURE =====
    elements.append(Paragraph("Signature : ____________________", styles['NormalSmall']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response
