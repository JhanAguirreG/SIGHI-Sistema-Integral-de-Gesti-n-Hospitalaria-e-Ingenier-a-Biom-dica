import os
import base64

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .decorators import rol_requerido
from .models import Institucion, Servicio, Equipo, InspeccionDiaria
from accounts.models import PerfilUsuario


# ==========================================================
# DASHBOARD SEGÚN ROL
# ==========================================================
@login_required
def dashboard(request):
    perfil = getattr(request.user, 'perfilusuario', None)
    if perfil is None:
        messages.error(request, "Tu usuario no tiene perfil asignado.")
        return redirect('login')

    if perfil.rol == 'SUPERADMIN':
        context = {
            "total_clinicas": Institucion.objects.count(),
            "total_servicios": Servicio.objects.count(),
            "total_equipos": Equipo.objects.count(),
            "total_inspecciones": InspeccionDiaria.objects.count(),
            "inspecciones_por_clinica": (
                InspeccionDiaria.objects
                .values('institucion__nombre')
                .annotate(total=Count('id'))
                .order_by('institucion__nombre')
            ),
        }
        return render(request, 'dashboard_superadmin.html', context)

    elif perfil.rol == 'ADMIN_CLINICA':
        institucion = perfil.institucion
        context = {
            "institucion": institucion,
            "total_servicios": Servicio.objects.filter(institucion=institucion).count(),
            "total_equipos": Equipo.objects.filter(servicio__institucion=institucion).count(),
            "total_inspecciones": InspeccionDiaria.objects.filter(institucion=institucion).count(),
            "inspecciones_por_servicio": (
                InspeccionDiaria.objects
                .filter(institucion=institucion)
                .values('servicio__nombre')
                .annotate(total=Count('id'))
                .order_by('servicio__nombre')
            ),
        }
        return render(request, 'dashboard_admin.html', context)

    elif perfil.rol == 'BIOMEDICO':
        inspecciones = InspeccionDiaria.objects.filter(
            institucion=perfil.institucion
        ).order_by('-fecha', '-id')[:10]

        context = {
            "institucion": perfil.institucion,
            "inspecciones_recientes": inspecciones,
            "total_inspecciones": InspeccionDiaria.objects.filter(institucion=perfil.institucion).count(),
        }
        return render(request, 'dashboard_biomedico.html', context)

    return redirect('login')


# ==========================================================
# SELECCIONAR INSTITUCIÓN Y SERVICIO
# ==========================================================
@login_required
def seleccionar_servicio(request):
    perfil = getattr(request.user, 'perfilusuario', None)
    if perfil is None:
        messages.error(request, "Tu usuario no tiene perfil asignado.")
        return redirect('login')

    # SUPERADMIN ve todas las instituciones.
    # ADMIN_CLINICA y BIOMEDICO ven solo la suya.
    if perfil.rol == 'SUPERADMIN':
        instituciones = Institucion.objects.all()
    else:
        instituciones = Institucion.objects.filter(id=perfil.institucion.id)

    if request.method == "POST":
        institucion_id = request.POST.get("institucion")
        servicio_id = request.POST.get("servicio")

        if not institucion_id or not servicio_id:
            messages.error(request, "Debes seleccionar institución y servicio.")
            return render(request, "inspecciones/seleccionar.html", {
                "instituciones": instituciones
            })

        return redirect(
            f"/inspecciones/nueva/?institucion={institucion_id}&servicio={servicio_id}"
        )

    return render(request, "inspecciones/seleccionar.html", {
        "instituciones": instituciones
    })


# ==========================================================
# AJAX CARGAR SERVICIOS SEGÚN INSTITUCIÓN
# ==========================================================
@login_required
def cargar_servicios(request):
    institucion_id = request.GET.get("institucion_id")

    servicios = Servicio.objects.filter(institucion_id=institucion_id).order_by('nombre')

    data = [{"id": s.id, "nombre": s.nombre} for s in servicios]
    return JsonResponse(data, safe=False)


# ==========================================================
# NUEVA INSPECCIÓN
# ==========================================================
@login_required
def nueva_inspeccion(request):
    perfil = getattr(request.user, 'perfilusuario', None)
    if perfil is None:
        messages.error(request, "Tu usuario no tiene perfil asignado.")
        return redirect('login')

    institucion_id = request.GET.get("institucion")
    servicio_id = request.GET.get("servicio")

    # En producción, si el usuario no es SUPERADMIN,
    # la institución puede tomarse del perfil
    if perfil.rol != 'SUPERADMIN':
        institucion = perfil.institucion
        servicio = get_object_or_404(
            Servicio,
            id=servicio_id,
            institucion=institucion
        )
    else:
        institucion = get_object_or_404(Institucion, id=institucion_id)
        servicio = get_object_or_404(Servicio, id=servicio_id, institucion=institucion)

    equipos = servicio.equipos.all().order_by('nombre')

    if request.method == "POST":
        # Consecutivo por servicio
        ultimo = InspeccionDiaria.objects.filter(
            servicio=servicio
        ).order_by('-consecutivo').first()

        nuevo_consecutivo = (ultimo.consecutivo + 1) if ultimo else 1

        inspeccion = InspeccionDiaria.objects.create(
            institucion=institucion,
            servicio=servicio,
            consecutivo=nuevo_consecutivo,
            observaciones=request.POST.get("observaciones", "")
        )

        # Guardar firmas
        def guardar_firma(base64_string, nombre):
            if base64_string:
                formato, imgstr = base64_string.split(';base64,')
                ext = formato.split('/')[-1]
                file_name = f"{nombre}_{inspeccion.id}.{ext}"
                return ContentFile(base64.b64decode(imgstr), name=file_name)
            return None

        firma_jefe = guardar_firma(request.POST.get("firma_jefe"), "firma_jefe")
        firma_verificacion = guardar_firma(request.POST.get("firma_verificacion"), "firma_verificacion")

        if firma_jefe:
            inspeccion.firma_jefe.save(firma_jefe.name, firma_jefe, save=False)

        if firma_verificacion:
            inspeccion.firma_verificacion.save(firma_verificacion.name, firma_verificacion, save=False)

        inspeccion.save()

        # Generar PDF
        pdf_dir = os.path.join(settings.MEDIA_ROOT, "pdfs")
        os.makedirs(pdf_dir, exist_ok=True)

        pdf_path = os.path.join(pdf_dir, f"inspeccion_{inspeccion.id}.pdf")
        doc = SimpleDocTemplate(pdf_path, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        elements.append(Paragraph("<b>INSPECCIÓN PERIÓDICA EQUIPOS BIOMÉDICOS</b>", styles["Title"]))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(f"<b>Institución:</b> {institucion.nombre}", styles["Normal"]))
        elements.append(Paragraph(f"<b>Servicio:</b> {servicio.nombre}", styles["Normal"]))
        elements.append(Paragraph(f"<b>Consecutivo:</b> {inspeccion.consecutivo}", styles["Normal"]))
        elements.append(Paragraph(f"<b>Fecha:</b> {inspeccion.fecha}", styles["Normal"]))
        elements.append(Spacer(1, 12))

        tabla_data = [["EQUIPO", "OBSERVACIÓN"]]
        for equipo in equipos:
            obs = request.POST.get(f"observacion_{equipo.id}", "")
            tabla_data.append([equipo.nombre, obs])

        tabla = Table(tabla_data, colWidths=[250, 250])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f37021")),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(tabla)

        elements.append(Spacer(1, 12))
        elements.append(Paragraph("<b>OBSERVACIONES GENERALES:</b>", styles["Normal"]))
        elements.append(Paragraph(inspeccion.observaciones or "", styles["Normal"]))

        doc.build(elements)

        inspeccion.pdf = f"pdfs/inspeccion_{inspeccion.id}.pdf"
        inspeccion.save()

        messages.success(request, "Inspección creada correctamente.")
        return redirect('dashboard')

    return render(request, "inspecciones/nueva.html", {
        "servicio": servicio,
        "equipos": equipos
    })


# ==========================================================
# LISTA DE INSPECCIONES
# ==========================================================
@login_required
def lista_inspecciones(request):
    perfil = getattr(request.user, 'perfilusuario', None)
    if perfil is None:
        messages.error(request, "Tu usuario no tiene perfil asignado.")
        return redirect('login')

    inspecciones = InspeccionDiaria.objects.all()

    if perfil.rol != "SUPERADMIN":
        inspecciones = inspecciones.filter(institucion=perfil.institucion)

    servicio_id = request.GET.get("servicio")
    if servicio_id:
        inspecciones = inspecciones.filter(servicio_id=servicio_id)

    inspecciones = inspecciones.order_by("-fecha", "-id")
    servicios = Servicio.objects.all()

    return render(request, "lista_inspecciones.html", {
        "inspecciones": inspecciones,
        "servicios": servicios,
    })


# ==========================================================
#           CRUD INSTITUCIONES
# ==========================================================

from .forms import InstitucionForm


@login_required
@rol_requerido("SUPERADMIN")
def lista_instituciones(request):

    instituciones = Institucion.objects.all().order_by("nombre")

    return render(
        request,
        "administracion/instituciones/lista.html",
        {
            "instituciones": instituciones
        }
    )


@login_required
@rol_requerido("SUPERADMIN")
def crear_institucion(request):

    form = InstitucionForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(
            request,
            "Institución creada correctamente."
        )
        return redirect("lista_instituciones")

    return render(
        request,
        "administracion/instituciones/formulario.html",
        {
            "form": form,
            "titulo": "Nueva Institución"
        }
    )


@login_required
@rol_requerido("SUPERADMIN")
def editar_institucion(request,id):

    institucion=get_object_or_404(
        Institucion,
        id=id
    )

    form=InstitucionForm(
        request.POST or None,
        instance=institucion
    )

    if form.is_valid():

        form.save()

        messages.success(
            request,
            "Institución actualizada."
        )

        return redirect(
            "lista_instituciones"
        )

    return render(

        request,

        "administracion/instituciones/formulario.html",

        {

            "form":form,

            "titulo":"Editar Institución"

        }

    )


@login_required
@rol_requerido("SUPERADMIN")
def eliminar_institucion(request,id):

    institucion=get_object_or_404(
        Institucion,
        id=id
    )

    if request.method=="POST":

        institucion.delete()

        messages.success(
            request,
            "Institución eliminada."
        )

        return redirect(
            "lista_instituciones"
        )

    return render(

        request,

        "administracion/instituciones/eliminar.html",

        {

            "institucion":institucion

        }

    )