from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.forms import modelformset_factory
from django.db import transaction
from django.utils import timezone
from .models import StockBoisson, AchatBoisson, CommandeBoisson, VenteBoisson
from .forms import AchatBoissonForm, CommandeBoissonForm, VenteBoissonForm, CommandeBoissonFormSet, VenteBoissonFormSet

# -----------------------------
# ACHATS
# -----------------------------
from django.shortcuts import render
from django.db.models import Sum, Avg, Count
from django.db.models.functions import TruncMonth
from .models import AchatBoisson

def achat_list(request):
    # ================= BASE QUERY =================
    achats = AchatBoisson.objects.all().order_by('-date')
    # ================= RECHERCHE PRODUIT =================
    q = request.GET.get("q")
    if q:
        q = q.upper()  # forcer MAJUSCULE
        achats = achats.filter(produit__icontains=q)

    # ================= FILTRE DATES =================
    date_debut = request.GET.get("date_debut")
    date_fin = request.GET.get("date_fin")

    if date_debut:
        achats = achats.filter(date__gte=date_debut)

    if date_fin:
        achats = achats.filter(date__lte=date_fin)

    # ================= TRI =================
    achats = achats.order_by("-date")

    # ================= STATISTIQUES =================
    total_achats = achats.aggregate(
        total=Sum("prix_achat_unitaire")
    )["total"] or 0

    moyenne_achats = achats.aggregate(
        moyenne=Avg("prix_achat_unitaire")
    )["moyenne"] or 0

    nombre_achats = achats.count()

    # ================= GRAPHIQUE MENSUEL =================
    achats_mensuels = (
        achats
        .annotate(mois=TruncMonth("date"))
        .values("mois")
        .annotate(total=Sum("prix_achat_unitaire"))
        .order_by("mois")
    )

    chart_labels = [a["mois"].strftime("%m/%Y") for a in achats_mensuels]
    chart_data = [float(a["total"]) for a in achats_mensuels]

    # ================= TABLEAU MENSUEL =================
    tableau_mensuel = (
        achats
        .annotate(mois=TruncMonth("date"))
        .values("mois")
        .annotate(
            quantite=Sum("quantite"),
            total=Sum("prix_achat_unitaire"),
            nombre=Count("id")
        )
        .order_by("mois")
    )

    tableau_mensuel = [
        {
            "mois": row["mois"].strftime("%m/%Y"),
            "quantite": row["quantite"],
            "total": row["total"],
            "nombre": row["nombre"],
        }
        for row in tableau_mensuel
    ]

    # ================= ALERTES STOCK BAS =================
    SEUIL_STOCK = 10

    alertes_stock = (
        AchatBoisson.objects
        .values("produit")
        .annotate(stock=Sum("quantite"))
        .filter(stock__lte=SEUIL_STOCK)
        .order_by("stock")
    )

    # ================= CONTEXTE =================
    context = {
        "achats": achats,
        "total_achats": total_achats,
        "moyenne_achats": round(moyenne_achats, 2),
        "nombre_achats": nombre_achats,
        "chart_labels": chart_labels,
        "chart_data": chart_data,
        "tableau_mensuel": tableau_mensuel,
        "alertes_stock": alertes_stock,
    }

    return render(request, "achat/achat_list.html", context)
################################

def achat_detail(request, pk):
    achat = get_object_or_404(AchatBoisson, pk=pk)
    return render(request, 'achat/achat_detail.html', {'achat': achat})

#######################################

from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import AchatBoissonForm

def achat_create(request):
    if request.method == 'POST':
        form = AchatBoissonForm(request.POST)
        if form.is_valid():
            # Forcer produit en majuscule
            achat = form.save(commit=False)
            if achat.produit:
                achat.produit = achat.produit.upper()
            achat.save()

            messages.success(request, "Achat enregistré avec succès !")
            return redirect('gestion_terrasse:achat_list')
        else:
            messages.error(
                request,
                "Erreur lors de l'enregistrement de l'achat. Vérifiez les informations saisies."
            )
    else:
        form = AchatBoissonForm()

    return render(
        request,
        'achat/achat_form.html',
        {
            'form': form
        }
    )



############################################
from django.db import transaction

def achat_delete(request, pk):
    achat = get_object_or_404(AchatBoisson, pk=pk)

    if request.method == 'POST':
        try:
            with transaction.atomic():
                # 🔥 RETIRER LA QUANTITÉ DU STOCK
                stock = StockBoisson.objects.get(produit=achat.produit)
                stock.quantite -= achat.quantite

                if stock.quantite <= 0:
                    stock.delete()  # ✅ supprimer le stock si plus rien
                else:
                    stock.save()

                achat.delete()

            messages.success(request, "Achat supprimé et stock mis à jour avec succès !")

        except StockBoisson.DoesNotExist:
            messages.error(request, "Stock introuvable pour ce produit.")

        return redirect('gestion_terrasse:achat_list')

    return render(request, 'achat/achat_confirm_delete.html', {'achat': achat})


# -----------------------------
# COMMANDES
# -----------------------------
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.forms import modelformset_factory
from django.db import transaction
from django.contrib import messages
from django.http import HttpResponse
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import uuid

from .models import CommandeBoisson, StockBoisson
from .forms import CommandeBoissonForm


# -----------------------------
# Liste de toutes les commandes
# -----------------------------
def commande_list(request):
    commandes = CommandeBoisson.objects.order_by('-date')
    return render(request, 'commande/commande_list.html', {'commandes': commandes})

###############################
from openpyxl import Workbook
from django.http import HttpResponse
from .models import CommandeBoisson

def export_commandes_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Commandes"

    ws.append([
        "Ticket",
        "Produit",
        "Quantité",
        "Utilisateur",
        "Date"
    ])

    commandes = CommandeBoisson.objects.order_by('-date')

    for c in commandes:
        ws.append([
            str(c.ticket_id),                    # ✅ FIX UUID
            str(c.produit),
            c.quantite,
            str(c.user.email) if c.user else '',
            c.date.strftime("%d/%m/%Y %H:%M")
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=commandes.xlsx'

    wb.save(response)
    return response


###############################
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.http import HttpResponse

def export_commandes_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename=commandes.pdf'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    y = height - 40
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, y, "Liste des commandes")
    y -= 30

    p.setFont("Helvetica", 10)

    commandes = CommandeBoisson.objects.order_by('-date')

    for c in commandes:
        ligne = f"{c.ticket_id} | {c.produit} | Qté: {c.quantite} | {c.date.strftime('%d/%m/%Y %H:%M')}"
        p.drawString(40, y, ligne)
        y -= 18

        if y < 40:
            p.showPage()
            p.setFont("Helvetica", 10)
            y = height - 40

    p.showPage()
    p.save()
    return response


# -----------------------------
# Détail d'une commande par pk
# -----------------------------
def commande_detail(request, pk):
    commande = get_object_or_404(CommandeBoisson, pk=pk)
    return render(request, 'commande/commande_detail.html', {'commande': commande})


# -----------------------------
# Création d'une commande
# -----------------------------
def commande_create(request):
    CommandeFormSet = modelformset_factory(
        CommandeBoisson,
        form=CommandeBoissonForm,
        extra=1,
        can_delete=True
    )

    if request.method == 'POST':
        formset = CommandeFormSet(request.POST, queryset=CommandeBoisson.objects.none())
        if formset.is_valid():
            ticket_id = uuid.uuid4()
            try:
                with transaction.atomic():
                    for form in formset:
                        if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                            commande = form.save(commit=False)
                            commande.ticket_id = ticket_id

                            # ✅ Assigner soit l'utilisateur, soit le profil
                            if request.user.is_authenticated and not request.user.is_anonymous:
                                # Si c'est un User classique
                                commande.user = request.user
                            else:
                                # Si c'est un profil connecté (stocké dans la session)
                                profile_id = request.session.get('profile_id')
                                if profile_id:
                                    from profiles.models import Profile
                                    try:
                                        commande.profile = Profile.objects.get(pk=profile_id)
                                    except Profile.DoesNotExist:
                                        commande.profile = None


                            commande.save()
                messages.success(request, "Bon de commande créé avec succès !")
                return redirect('gestion_terrasse:commande_detail_view', ticket_id=ticket_id)
            except Exception as e:
                messages.error(request, f"Erreur : {e}")
        else:
            messages.error(request, "Formulaire invalide")
    else:
        formset = CommandeFormSet(queryset=CommandeBoisson.objects.none())

    stock = StockBoisson.objects.all()
    return render(request, 'commande/commande_form.html', {
        'formset': formset,
        'stock': stock
    })




# -----------------------------
# Détail d'une commande par ticket_id
# -----------------------------
def commande_detail_view(request, ticket_id):
    commandes = CommandeBoisson.objects.filter(ticket_id=ticket_id).select_related('produit', 'user', 'profile')
    if not commandes.exists():
        return render(request, 'commande/commande_not_found.html', {'ticket_id': ticket_id})
    return render(request, 'commande/commande_detail_multi.html', {
        'commandes': commandes,
        'ticket_id': ticket_id,
    })


# -----------------------------
# Supprimer une commande
# -----------------------------
def commande_delete(request, pk):
    commande = get_object_or_404(CommandeBoisson, pk=pk)
    if request.method == 'POST':
        commande.delete()
        messages.success(request, "Commande supprimée avec succès !")
        return redirect('gestion_terrasse:commande_list')
    return render(request, 'commande/commande_confirm_delete.html', {'commande': commande})


# -----------------------------
# Générer PDF d'une commande
# -----------------------------
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import mm
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
import qrcode

from django.contrib.staticfiles import finders
from .models import CommandeBoisson


def commande_detail_pdf(request, ticket_id):
    commandes = (
        CommandeBoisson.objects
        .filter(ticket_id=ticket_id)
        .select_related('produit', 'user', 'profile')
        .order_by('produit__produit')
    )

    if not commandes.exists():
        return HttpResponse("Commande introuvable.", status=404)

    first = commandes.first()
    date_str = first.date.strftime('%d/%m/%Y %H:%M')

    user_str = first.user.get_full_name() if first.user else "-"
    profile_str = first.profile.nom if first.profile else "-"

    # Réponse PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="bon_commande_{ticket_id}.pdf"'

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
    styles.add(ParagraphStyle(
        name='CenterTitle',
        alignment=TA_CENTER,
        fontSize=14,
        spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name='CenterSmall',
        alignment=TA_CENTER,
        fontSize=10,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name='NormalSmall',
        fontSize=10,
        spaceAfter=2
    ))

    elements = []

    # LOGO
    logo_path = finders.find('images/logo.png')
    if logo_path:
        elements.append(Image(logo_path, width=60 * mm, height=30 * mm))
        elements.append(Spacer(1, 2))

    # ===== EN-TÊTE =====
    elements.append(Paragraph("<b>LEE LODGE</b>", styles['CenterTitle']))
    elements.append(Paragraph("BON DE COMMANDE", styles['CenterSmall']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("**********************************", styles['CenterSmall']))
    elements.append(Spacer(1, 3))

    # ===== INFOS =====
    elements.append(Paragraph(f"Date : {date_str}", styles['NormalSmall']))
    elements.append(Paragraph(
        f"Commandé(e) par : {user_str} ({profile_str})",
        styles['NormalSmall']
    ))
    elements.append(Paragraph(
        f"N° Commande : {ticket_id}",
        styles['NormalSmall']
    ))

    elements.append(Spacer(1, 3))
    elements.append(Paragraph("**********************************", styles['CenterSmall']))
    elements.append(Spacer(1, 3))

    # ===== PRODUITS =====
    # ===== PRODUITS =====
    elements.append(Paragraph("<b>PRODUITS COMMANDÉS</b>", styles['CenterSmall']))
    elements.append(Spacer(1, 2))

    for c in commandes:
        elements.append(
            Paragraph(
                f"- {c.produit.produit} x {c.quantite}",
                styles['NormalSmall']
            )
        )



    elements.append(Spacer(1, 4))
    elements.append(Paragraph("**********************************", styles['CenterSmall']))
    elements.append(Spacer(1, 4))

    # ===== QR CODE =====
    qr_text = (
        f"LEE LODGE\n"
        f"BON DE COMMANDE\n"
        f"N° : {ticket_id}\n"
        f"Date : {date_str}\n"
        f"Utilisateur : {user_str} ({profile_str})"
    )
    qr_img = qrcode.make(qr_text)
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)

    elements.append(Image(qr_buffer, width=30 * mm, height=30 * mm))
    elements.append(Spacer(1, 4))

    # SIGNATURE
    elements.append(
        Paragraph("Signature : ____________________", styles['NormalSmall'])
    )

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)

    return response

######################################################################################################
from django.db.models import Max

def bon_commandes_list(request):
    tickets = (
        CommandeBoisson.objects
        .values('ticket_id')
        .annotate(date_recente=Max('date'))
        .order_by('-date_recente')
    )

    return render(request, 'gestion_terrasse/bon_commandes_list.html', {
        'tickets': tickets
    })
###########################################

def bon_commandes_detail(request, ticket_id):
    commandes = CommandeBoisson.objects.filter(ticket_id=ticket_id)
    return render(request, 'gestion_terrasse/bon_commandes_detail.html', {
        'commandes': commandes
    })


######################################################################################################
# -----------------------------
# VENTES
# -----------------------------
from .models import VenteBoisson
from .forms import VenteBoissonForm
from reportlab.lib.pagesizes import mm
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle

# -----------------------------
# Liste des ventes
# -----------------------------
def vente_list(request):
    ventes = VenteBoisson.objects.order_by('-date')
    return render(request, 'vente/vente_list.html', {'ventes': ventes})

###############################
from django.utils import timezone

def filtrer_ventes_par_periode(periode):
    today = timezone.now()

    qs = VenteBoisson.objects.all()

    if periode == "journalier":
        qs = qs.filter(date__date=today.date())

    elif periode == "mensuel":
        qs = qs.filter(
            date__year=today.year,
            date__month=today.month
        )

    elif periode == "annuel":
        qs = qs.filter(date__year=today.year)

    return qs.order_by('-date')

###############################
from openpyxl import Workbook
from django.http import HttpResponse

def export_ventes_excel(request, periode):
    ventes = filtrer_ventes_par_periode(periode)

    wb = Workbook()
    ws = wb.active
    ws.title = f"Ventes {periode}"

    # 🧾 En-têtes (TOUS les champs)
    ws.append([
        "Date",
        "Produit",
        "Quantité",
        "Catégorie",
        "Prix unitaire",
        "Montant total",
        "Ticket",
        "Utilisateur",
        "Profil",
        "Remarque",
    ])

    for v in ventes:
        # prix unitaire selon catégorie
        if v.categorie == "VIP":
            prix_unitaire = v.produit.prix_vip
        elif v.categorie == "RESTAURANT":
            prix_unitaire = v.produit.prix_restaurant
        else:
            prix_unitaire = v.produit.prix_standard

        ws.append([
            v.date.strftime("%d/%m/%Y %H:%M"),
            str(v.produit.produit),
            v.quantite,
            v.categorie,
            prix_unitaire,
            v.prix,                       # propriété calculée
            str(v.ticket_id),             # UUID → str
            str(v.user.email) if v.user else "",
            str(v.profile.nom) if v.profile else "",
            v.remarque or "",
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename=ventes_{periode}.xlsx'

    wb.save(response)
    return response
###############################
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def export_ventes_pdf(request, periode):
    ventes = filtrer_ventes_par_periode(periode)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=ventes_{periode}.pdf'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    y = height - 40
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, y, f"Ventes {periode.upper()}")
    y -= 30

    p.setFont("Helvetica", 9)

    total_general = 0

    for v in ventes:
        ligne = (
            f"{v.date.strftime('%d/%m/%Y')} | "
            f"{v.produit.produit} | "
            f"Qté: {v.quantite} | "
            f"{v.categorie} | "
            f"Total: {v.prix}"
        )

        p.drawString(40, y, ligne)
        total_general += v.prix
        y -= 15

        if y < 50:
            p.showPage()
            p.setFont("Helvetica", 9)
            y = height - 40

    # 🔢 Total
    y -= 20
    p.setFont("Helvetica-Bold", 11)
    p.drawString(40, y, f"TOTAL GÉNÉRAL : {total_general}")

    p.showPage()
    p.save()
    return response

# -----------------------------
# Création d'une vente
# -----------------------------
import uuid
from django.shortcuts import render, redirect
from django.contrib import messages
from django.forms import modelformset_factory
from django.db import transaction

from .models import VenteBoisson, StockBoisson
from .forms import VenteBoissonForm
from profiles.models import Profile


def vente_create(request):
    VenteFormSet = modelformset_factory(
        VenteBoisson,
        form=VenteBoissonForm,
        extra=1,
        can_delete=True
    )

    if request.method == 'POST':
        formset = VenteFormSet(
            request.POST,
            queryset=VenteBoisson.objects.none()
        )

        if formset.is_valid():
            ticket_id = uuid.uuid4()

            try:
                with transaction.atomic():
                    for form in formset:
                        if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                            vente = form.save(commit=False)
                            vente.ticket_id = ticket_id

                            # ✅ CAS 1 : User Django connecté
                            if request.user.is_authenticated:
                                vente.user = request.user
                                vente.profile = None

                            # ✅ CAS 2 : Profil connecté via session
                            else:
                                profile_id = request.session.get('profile_id')
                                if profile_id:
                                    try:
                                        vente.profile = Profile.objects.get(pk=profile_id)
                                        vente.user = None
                                    except Profile.DoesNotExist:
                                        vente.profile = None
                                        vente.user = None

                            vente.save()

                messages.success(request, "Facture de vente créée avec succès !")
                return redirect(
                    'gestion_terrasse:vente_detail_view',
                    ticket_id=ticket_id
                )

            except Exception as e:
                messages.error(
                    request,
                    f"Erreur lors de la création de la facture : {e}"
                )

        else:
            messages.error(
                request,
                "Erreur dans les informations saisies pour la vente."
            )

    else:
        formset = VenteFormSet(
            queryset=VenteBoisson.objects.none()
        )

    stock = StockBoisson.objects.all()

    return render(
        request,
        'vente/vente_form.html',
        {
            'formset': formset,
            'stock': stock
        }
    )


# -----------------------------
# Détail d'une vente par pk
# -----------------------------
def vente_detail(request, pk):
    vente = get_object_or_404(VenteBoisson, pk=pk)
    return render(request, 'vente/vente_detail.html', {'vente': vente})


# -----------------------------
# Détail d'une vente par ticket_id
# -----------------------------
def vente_detail_view(request, ticket_id):
    ventes = VenteBoisson.objects.filter(ticket_id=ticket_id).select_related('produit', 'user', 'profile')
    if not ventes.exists():
        return render(request, 'vente/vente_not_found.html', {'ticket_id': ticket_id})
    return render(request, 'vente/vente_detail_multi.html', {
        'ventes': ventes,
        'ticket_id': ticket_id
    })


# -----------------------------
# Supprimer une vente
# -----------------------------
def vente_delete(request, pk):
    vente = get_object_or_404(VenteBoisson, pk=pk)
    if request.method == 'POST':
        vente.delete()
        messages.success(request, "Vente supprimée avec succès !")
        return redirect('gestion_terrasse:vente_list')
    return render(request, 'vente/vente_confirm_delete.html', {'vente': vente})


# -----------------------------
# PDF d'une vente
# -----------------------------
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import mm
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
import qrcode

from django.contrib.staticfiles import finders
from .models import VenteBoisson


def vente_detail_pdf(request, ticket_id):
    ventes = (
        VenteBoisson.objects
        .filter(ticket_id=ticket_id)
        .select_related('produit', 'user')
    )

    if not ventes.exists():
        return HttpResponse("Vente introuvable.", status=404)

    first = ventes.first()
    date_str = first.date.strftime('%d/%m/%Y %H:%M')
    user_str = first.user.email if first.user else "-"
    role_str = first.user.get_role_display() if first.user else "-"

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="facture_{ticket_id}.pdf"'

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=(80 * mm, 220 * mm),
        rightMargin=5,
        leftMargin=5,
        topMargin=5,
        bottomMargin=5
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CenterTitle', alignment=TA_CENTER, fontSize=14, spaceAfter=4))
    styles.add(ParagraphStyle(name='Center2', alignment=TA_CENTER, fontSize=9, spaceAfter=2))
    styles.add(ParagraphStyle(name='NormalSmall', fontSize=10, spaceAfter=2))

    elements = []

    # LOGO
    logo_path = finders.find('images/logo.png')
    if logo_path:
        elements.append(Image(logo_path, width=60 * mm, height=30 * mm))
        elements.append(Spacer(1, 2))

    # ===== EN-TÊTE =====
    elements.append(Paragraph("<b>LEE LODGE</b>", styles['CenterTitle']))
    elements.append(Paragraph("FACTURE DE VENTE", styles['Center2']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("**********************************", styles['Center2']))
    elements.append(Spacer(1, 3))

    # ===== INFOS UTILISATEUR =====
    elements.append(Paragraph(f"Date : {date_str}", styles['NormalSmall']))
    elements.append(Paragraph(f"Servi par : {user_str}", styles['NormalSmall']))
    elements.append(Paragraph(f"Rôle : {role_str}", styles['NormalSmall']))
    elements.append(Paragraph(f"N° Facture : {ticket_id}", styles['NormalSmall']))
    elements.append(Spacer(1, 3))
    elements.append(Paragraph("**********************************", styles['Center2']))
    elements.append(Spacer(1, 3))

    # ===== DÉTAILS DES VENTES =====
    elements.append(Paragraph("<b>DÉTAILS DE LA VENTE</b>", styles['Center2']))
    elements.append(Spacer(1, 2))

    total = 0
    for v in ventes:
        line_total = v.quantite * v.prix
        total += line_total
        elements.append(
            Paragraph(
                f"- {v.produit.produit} | Qté: {v.quantite} | PU: {v.prix} FC | Total: {line_total} FC",
                styles['NormalSmall']
            )
        )

    elements.append(Spacer(1, 3))
    elements.append(Paragraph("**********************************", styles['Center2']))
    elements.append(Spacer(1, 3))

    # ===== TOTAL =====
    elements.append(Paragraph(f"<b>TOTAL : {total} FC</b>", styles['CenterTitle']))
    elements.append(Spacer(1, 4))

    # ===== QR CODE =====
    qr_text = (
        f"LEE LODGE\n"
        f"FACTURE DE VENTE\n"
        f"N° : {ticket_id}\n"
        f"Date : {date_str}\n"
        f"Servi par : {user_str} ({role_str})\n"
        f"TOTAL : {total} FC"
    )
    qr_img = qrcode.make(qr_text)
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)
    elements.append(Image(qr_buffer, width=30 * mm, height=30 * mm))
    elements.append(Spacer(1, 3))

    # ===== INFOS LÉGALES =====
    elements.append(Paragraph("**********************************", styles['Center2']))
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("RCCM : CD/KWZ/RCCM/25-A-00206", styles['Center2']))
    elements.append(Paragraph("IDNAT : 14-I5500-N77465Y", styles['Center2']))
    elements.append(
        Paragraph(
            "Adresse : 15, Avenue Maman MUJINGA, Quartier MUNUNKA, "
            "Commune de Manika, Kolwezi, Lualaba, RDC",
            styles['Center2']
        )
    )
    elements.append(Spacer(1, 2))
    elements.append(Paragraph("Merci pour votre confiance", styles['Center2']))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)

    return response


# -----------------------------
# STOCK
# -----------------------------
def stock_list(request):
    stock = StockBoisson.objects.all().order_by('produit')
    stock_with_last_date = []
    for s in stock:
        last_achat = AchatBoisson.objects.filter(produit=s.produit).order_by('-date').first()
        stock_with_last_date.append({'stock': s, 'last_date': last_achat.date if last_achat else None})

    return render(request, 'stock/stock_list.html', {'stock': stock_with_last_date})

