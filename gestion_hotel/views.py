from django.shortcuts import render, redirect, get_object_or_404
from .models import Chambre, Reservation, Location, Facture
from .forms import ChambreForm, ReservationForm, LocationForm

#######################
# Chambres
#######################

def create_chambre(request):
    form = ChambreForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('gestion_hotel:liste_chambres')
    return render(request, 'gestion_hotel/chambre_form.html', {'form': form})

def liste_chambres(request):
    chambres = Chambre.objects.all()
    return render(request, 'gestion_hotel/liste_chambres.html', {'chambres': chambres})

def chambre_detail(request, chambre_id):
    chambre = get_object_or_404(Chambre, id=chambre_id)
    return render(request, 'gestion_hotel/chambre_detail.html', {'chambre': chambre})

def chambre_edit(request, chambre_id):
    chambre = get_object_or_404(Chambre, id=chambre_id)
    form = ChambreForm(request.POST or None, instance=chambre)
    if form.is_valid():
        form.save()
        return redirect('gestion_hotel:liste_chambres')
    return render(request, 'gestion_hotel/chambre_form.html', {'form': form, 'edit': True})

def chambre_delete(request, chambre_id):
    chambre = get_object_or_404(Chambre, id=chambre_id)
    if request.method == 'POST':
        chambre.delete()
        return redirect('gestion_hotel:liste_chambres')
    return render(request, 'gestion_hotel/chambre_confirm_delete.html', {'chambre': chambre})

#######################
# Réservations
#######################

def reserver_chambre(request):
    form = ReservationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('gestion_hotel:liste_reservations')
    return render(request, 'gestion_hotel/reservation_form.html', {'form': form})

def liste_reservations(request):
    reservations = Reservation.objects.all()
    return render(request, 'gestion_hotel/liste_reservations.html', {'reservations': reservations})

def reservation_detail(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id)
    return render(request, 'gestion_hotel/reservation_detail.html', {'reservation': reservation})

def reservation_edit(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id)
    form = ReservationForm(request.POST or None, instance=reservation)
    if form.is_valid():
        form.save()
        return redirect('gestion_hotel:liste_reservations')
    return render(request, 'gestion_hotel/reservation_form.html', {'form': form, 'edit': True})

def reservation_delete(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id)
    if request.method == 'POST':
        reservation.delete()
        return redirect('gestion_hotel:liste_reservations')
    return render(request, 'gestion_hotel/reservation_delete.html', {'reservation': reservation})

#######################
# Locations
#######################

def louer_chambre(request):
    form = LocationForm(request.POST or None)
    if form.is_valid():
        location = form.save()
        # chambre occupée
        chambre = location.chambre
        chambre.disponible = False
        chambre.save()
        # facture automatique
        Facture.objects.create(location=location)
        return redirect('gestion_hotel:facture', location.id)
    return render(request, 'gestion_hotel/location_form.html', {'form': form})

def liste_locations(request):
    locations = Location.objects.all()
    return render(request, 'gestion_hotel/liste_locations.html', {'locations': locations})

def location_detail(request, location_id):
    location = get_object_or_404(Location, id=location_id)
    return render(request, 'gestion_hotel/location_detail.html', {'location': location})

def location_edit(request, location_id):
    location = get_object_or_404(Location, id=location_id)
    form = LocationForm(request.POST or None, instance=location)
    if form.is_valid():
        form.save()
        return redirect('gestion_hotel:liste_locations')
    return render(request, 'gestion_hotel/location_form.html', {'form': form, 'edit': True})

def location_delete(request, location_id):
    location = get_object_or_404(Location, id=location_id)
    if request.method == 'POST':
        location.delete()
        return redirect('gestion_hotel:liste_locations')
    return render(request, 'gestion_hotel/location_delete.html', {'location': location})

#######################
# Facture
#######################

def facture(request, location_id):
    facture = get_object_or_404(Facture, location_id=location_id)
    return render(request, 'gestion_hotel/facture.html', {'facture': facture})

########################

from django.http import HttpResponse 
from django.shortcuts import get_object_or_404
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import mm
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
import qrcode

from django.contrib.staticfiles import finders
from .models import Facture

def facture_pdf(request, facture_id):
    facture = get_object_or_404(Facture, id=facture_id)
    location = facture.location
    chambre = location.chambre

    # Réponse PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="facture_{facture.id}.pdf"'

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=(80 * mm, 220 * mm),
        rightMargin=5,
        leftMargin=5,
        topMargin=5,
        bottomMargin=5,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Center', alignment=TA_CENTER, fontSize=16, spaceAfter=4))
    styles.add(ParagraphStyle(name='Center2', alignment=TA_CENTER, fontSize=10, spaceAfter=3))
    styles.add(ParagraphStyle(name='NormalSmall', fontSize=12, spaceAfter=4))

    elements = []

    # LOGO
    logo_path = finders.find('images/logo.png')
    if logo_path:
        elements.append(Image(logo_path, width=60*mm, height=40*mm))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("<b>LEE LODGE</b>", styles['Center']))
    elements.append(Paragraph("Restaurant - Bar - Hôtel", styles['Center2']))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("*****************", styles['Center']))
    elements.append(Spacer(1, 4))

    # INFOS CLIENT
    elements.append(Paragraph(f"Client : {location.nom_client}", styles['NormalSmall']))
    elements.append(Paragraph(f"Chambre : {chambre.numero}", styles['NormalSmall']))
    elements.append(Paragraph(f"Type de séjour : {location.get_type_location_display()}", styles['NormalSmall']))
    elements.append(
        Paragraph(f"Entrée : {location.date_entree.strftime('%d-%m-%Y')}", styles['NormalSmall'])
    )

    elements.append(
        Paragraph(
            f"Sortie : {(location.date_sortie.strftime('%d-%m-%Y') if location.date_sortie else '-')}",
            styles['NormalSmall']
        )
    )

    elements.append(Spacer(1, 4))
    elements.append(Paragraph("*****************", styles['Center']))
    elements.append(Spacer(1, 4))

    # CALCUL
    if location.type_location == 'pause':
        elements.append(Paragraph("Durée : 1 jour", styles['NormalSmall']))
        elements.append(Paragraph(f"Prix pause : {chambre.prix_pause} USD", styles['NormalSmall']))
    else:
        elements.append(Paragraph(f"Nombre de jours : {location.nombre_jours}", styles['NormalSmall']))
        elements.append(Paragraph(f"Prix/jour : {chambre.prix_24h} USD", styles['NormalSmall']))

    elements.append(Paragraph(f"Remise : {location.remise} USD", styles['NormalSmall']))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph("*****************", styles['Center']))
    elements.append(Spacer(1, 4))

    # TOTAL
    elements.append(Paragraph(f"<b>TOTAL : {facture.montant} USD</b>", styles['Center']))
    elements.append(Spacer(1, 6))

    # QR CODE
    qr_text = (
        f"Client : {location.nom_client}\n"
        f"Entrée : {location.date_entree}\n"
        f"Sortie : {location.date_sortie or '-'}\n"
        "www.leelodge.com\n"
        "LEE LODGE\n"
        "RCCM : CD/KWZ/RCCM/25-A-00206\n"
        "IDNAT : 14-I5500-N77465Y\n"
        f"TOTAL : {facture.montant} USD"
    )
    qr_img = qrcode.make(qr_text)
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)

    elements.append(Image(qr_buffer, width=30*mm, height=30*mm))
    elements.append(Spacer(1, 2))

    # INFOS BAS DE FACTURE
    elements.append(Paragraph("RCCM : CD/KWZ/RCCM/25-A-00206", styles['Center2']))
    elements.append(Paragraph("IDNAT : 14-I5500-N77465Y", styles['Center2']))
    elements.append(Paragraph("Adresse : 15, Avenue Maman MUJINGA, Quartier MUNUNKA, Commune de Manika, Kolwezi, Lualaba, RDC", styles['Center2']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("Merci pour votre confiance", styles['Center2']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)

    return response

