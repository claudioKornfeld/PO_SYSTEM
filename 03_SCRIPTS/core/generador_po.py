#!/usr/bin/env python3
"""
Módulo Generador de Purchase Orders
Lógica de negocio para crear POs: selección de productos, cálculo de totales,
guardado en Access y generación de PDF.
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER

from utils.access_connector import AccessConnector


# ============================================================================
# DATOS FIJOS DE LILIS S.A.
# ============================================================================

DATOS_LILIS = {
    'nombre':    'LILIS S.A.',
    'direccion': 'Cordoba 2302 piso 1º',
    'ciudad':    'Ciudad Autonoma de Buenos Aires',
    'pais':      'Rep. Argentina',
    'destino':   'C1028AAP ARGENTINA BUENOS AIRES',
}

DATOS_COMPRADOR = {
    'nombre':    'Eduardo Paez',
    'telefono':  '+54 11 4951 7816',
    'fax':       '+54 11 4951 7816',
    'email':     'edupa@lilis.com.ar',
}

TERMINOS_DEFAULT = {
    'payment_terms': 'Anticipado',
    'terms_of_sale': 'FOB',
}


# ============================================================================
# HELPERS
# ============================================================================

def calcular_sku(nrocatalogo, nrostock):
    """
    Combina proveedor_nrocatalogo y proveedor_nrostock en un único SKU.

    Lógica:
        - Si solo uno tiene dato → ese es el SKU
        - Si ambos tienen dato  → se concatenan con espacio
        - Si ninguno tiene dato → retorna '—'
    """
    partes = []
    for v in [nrocatalogo, nrostock]:
        if v and str(v).strip() not in ('', 'nan', 'None'):
            partes.append(str(v).strip())
    return ' '.join(partes) if partes else '—'


def formatear_precio(valor):
    """Formatea un número como precio con separador de miles y 2 decimales"""
    try:
        return f"{float(valor):,.2f}"
    except (TypeError, ValueError):
        return '0,00'


# ============================================================================
# CLASE PRINCIPAL
# ============================================================================

class GeneradorPO:
    """
    Genera Purchase Orders completas:
      1. Lee proveedores y productos desde Access
      2. Recibe la selección del usuario (desde ventana_po.py)
      3. Guarda la PO en Access (cabecera + detalle)
      4. Genera el PDF
    """

    def __init__(self, rutas, logger):
        self.rutas   = rutas
        self.logger  = logger

    # ------------------------------------------------------------------ #
    # LECTURA DE DATOS PARA LA INTERFAZ
    # ------------------------------------------------------------------ #

    def get_proveedores(self):
        """
        Retorna lista de proveedores disponibles en Access.

        Returns:
            pd.DataFrame con columnas: id_proveedor, nombre
        """
        with AccessConnector(self.rutas, self.logger) as db:
            df = db.leer_proveedores()

        if df.empty:
            return df

        return df[['id_proveedor', 'nombre']].sort_values('nombre').reset_index(drop=True)

    def get_terminos(self):
        """
        Retorna las listas de términos de pago y venta desde Access.

        Returns:
            dict: {'pago': [...], 'venta': [...]}
        """
        with AccessConnector(self.rutas, self.logger) as db:
            return {
                'pago':  db.leer_terminos_pago(),
                'venta': db.leer_terminos_venta(),
            }

    def get_productos_proveedor(self, id_proveedor):
        """
        Retorna todos los productos de un proveedor desde Access,
        con columna 'tiene_existencia' para marcar los que tienen stock.

        Args:
            id_proveedor: Código del proveedor

        Returns:
            pd.DataFrame con todos los campos necesarios para la interfaz y la PO
        """
        with AccessConnector(self.rutas, self.logger) as db:
            df = db.ejecutar_query(
                "SELECT * FROM tbl_ProductoProveedor WHERE id_proveedor = ?",
                params=(int(id_proveedor),)
            )

        if df.empty:
            return df

        # Calcular SKU combinado
        df['sku'] = df.apply(
            lambda r: calcular_sku(
                r.get('proveedor_nrocatalogo'),
                r.get('proveedor_nrostock')
            ),
            axis=1
        )

        # Marcar productos con existencia
        df['tiene_existencia'] = df['exist_Lilis'].apply(
            lambda x: pd.notna(x) and float(x) > 0
        )

        return df.reset_index(drop=True)

    # ------------------------------------------------------------------ #
    # CREACIÓN Y GUARDADO DE LA PO
    # ------------------------------------------------------------------ #

    def crear_po_completa(self, id_proveedor, items, payment_terms=None,
                          terms_of_sale=None, observaciones='', usuario='sistema',
                          fecha=None):
        """
        Crea la PO completa en Access y genera el PDF.

        Args:
            id_proveedor:   Código del proveedor
            items:          Lista de dicts con:
                              - id_ProductoProveedor
                              - codigo_articulo
                              - descripcion_articulo  (descripcion Lilis)
                              - sku
                              - descripcion_proveedor (proveedor_nombre_producto)
                              - cantidad
                              - precio_unitario
                              - moneda
                              - proveedor_nrocatalogo
            payment_terms:  Si None usa el default
            terms_of_sale:  Si None usa el default
            observaciones:  Texto libre
            usuario:        Usuario que emite

        Returns:
            dict: {
                'numero_po': str,
                'archivo_pdf': Path,
                'total': float,
            }
        """
        if not items:
            raise ValueError("No hay items para generar la PO")

        pt = payment_terms or TERMINOS_DEFAULT['payment_terms']
        ts = terms_of_sale  or TERMINOS_DEFAULT['terms_of_sale']
        fecha_po = fecha if fecha else datetime.now()

        # Obtener datos del proveedor
        proveedor_info = self._get_info_proveedor(id_proveedor)

        with AccessConnector(self.rutas, self.logger) as db:

            # Detectar moneda predominante
            monedas = [i.get('moneda', 'USD') for i in items]
            moneda_po = max(set(monedas), key=monedas.count)

            # Crear cabecera en Access
            numero_po = db.crear_po(
                id_proveedor  = id_proveedor,
                moneda        = moneda_po,
                observaciones = observaciones,
                usuario       = usuario,
                fecha         = fecha_po,
            )

            # Preparar items para Access (campos que espera agregar_detalle_po)
            items_access = []
            for item in items:
                items_access.append({
                    'id_ProductoProveedor': item['id_ProductoProveedor'],
                    'codigo_articulo':      item['codigo_articulo'],
                    'descripcion_articulo': item['descripcion_articulo'],
                    'cantidad':             item['cantidad'],
                    'precio_unitario':      item['precio_unitario'],
                    'moneda':               item.get('moneda', 'USD'),
                    'proveedor_nrocatalogo': item.get('sku', ''),
                })

            total = db.agregar_detalle_po(numero_po, items_access)

            # Pasar a estado EMITIDA
            db.cambiar_estado_po(numero_po, 'emitida', usuario=usuario)

        self.logger.info(f"PO {numero_po} creada en Access. Total: {total:.2f}")

        # Generar PDF
        archivo_pdf = self._generar_pdf(
            numero_po     = numero_po,
            proveedor     = proveedor_info,
            items         = items,
            total         = total,
            moneda        = moneda_po,
            payment_terms = pt,
            terms_of_sale = ts,
            fecha_po      = fecha_po,
        )

        self.logger.info(f"PDF generado: {archivo_pdf.name}")

        return {
            'numero_po':   numero_po,
            'archivo_pdf': archivo_pdf,
            'total':       total,
        }

    def _get_info_proveedor(self, id_proveedor):
        """Lee datos del proveedor desde Access, resolviendo el nombre del país"""
        with AccessConnector(self.rutas, self.logger) as db:
            df = db.ejecutar_query(
                "SELECT * FROM tbl_Proveedores WHERE id_proveedor = ?",
                params=(int(id_proveedor),)
            )
            if df.empty:
                return {'nombre': str(id_proveedor), 'domicilio': '', 'email': '', 'pais_nombre': ''}

            info = df.iloc[0].to_dict()

            # Resolver código de país → nombre
            codigo_pais = info.get('pais', '')
            if codigo_pais and str(codigo_pais).strip() not in ('', 'nan', 'None'):
                info['pais_nombre'] = db.leer_nombre_pais(codigo_pais)
            else:
                info['pais_nombre'] = ''

        return info

    # ------------------------------------------------------------------ #
    # GENERACIÓN DEL PDF
    # ------------------------------------------------------------------ #

    def _generar_pdf(self, numero_po, proveedor, items, total,
                     moneda, payment_terms, terms_of_sale, fecha_po=None):
        """
        Genera el PDF de la PO replicando el formato de Lilis S.A.

        Returns:
            Path: Ruta del archivo PDF generado
        """
        # Nombre del archivo
        numero_limpio = numero_po.replace('/', '-').replace(' ', '_')
        nombre_pdf    = f"{numero_limpio}.pdf"
        archivo_pdf   = self.rutas.po_pdf / nombre_pdf

        # Configurar documento
        doc = SimpleDocTemplate(
            str(archivo_pdf),
            pagesize   = letter,
            rightMargin = 15*mm,
            leftMargin  = 15*mm,
            topMargin   = 15*mm,
            bottomMargin= 15*mm,
        )

        styles = getSampleStyleSheet()

        # Estilos personalizados
        estilo_titulo = ParagraphStyle(
            'Titulo',
            parent    = styles['Normal'],
            fontSize  = 16,
            fontName  = 'Helvetica-Bold',
            textColor = colors.HexColor('#1a1a6e'),
            alignment = TA_CENTER,
            spaceAfter= 4,
        )
        estilo_subtitulo = ParagraphStyle(
            'Subtitulo',
            parent    = styles['Normal'],
            fontSize  = 10,
            fontName  = 'Helvetica-Bold',
            textColor = colors.HexColor('#1a1a6e'),
            alignment = TA_CENTER,
            spaceAfter= 8,
        )
        estilo_normal = ParagraphStyle(
            'Normal2',
            parent    = styles['Normal'],
            fontSize  = 8,
            fontName  = 'Helvetica',
            spaceAfter= 2,
        )
        estilo_bold = ParagraphStyle(
            'Bold2',
            parent    = styles['Normal'],
            fontSize  = 8,
            fontName  = 'Helvetica-Bold',
            spaceAfter= 2,
        )
        estilo_label = ParagraphStyle(
            'Label',
            parent    = styles['Normal'],
            fontSize  = 7,
            fontName  = 'Helvetica-Bold',
            textColor = colors.grey,
        )

        elementos = []

        # ── TÍTULO ──
        elementos.append(Paragraph("Purchase Order", estilo_titulo))
        elementos.append(Paragraph("PURCHASE ORDER", estilo_subtitulo))
        elementos.append(Spacer(1, 3*mm))

        # ── CABECERA: Customer | PO Info ──
        fecha_str = fecha_po.strftime('%d/%m/%Y') if hasattr(fecha_po, 'strftime') else datetime.now().strftime('%d/%m/%Y')

        datos_cliente = [
            [Paragraph("<b>CUSTOMER</b>", estilo_bold),
             Paragraph(DATOS_LILIS['nombre'], estilo_bold),
             Paragraph("<b>PO Nr</b>", estilo_bold),
             Paragraph(numero_po, estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph(DATOS_LILIS['direccion'], estilo_normal),
             Paragraph("<b>Date</b>", estilo_bold),
             Paragraph(fecha_str, estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph(DATOS_LILIS['ciudad'], estilo_normal),
             Paragraph("<b>Buyer Name</b>", estilo_bold),
             Paragraph(DATOS_COMPRADOR['nombre'], estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph(DATOS_LILIS['pais'], estilo_normal),
             Paragraph("<b>Phone #</b>", estilo_bold),
             Paragraph(DATOS_COMPRADOR['telefono'], estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph('', estilo_normal),
             Paragraph("<b>Fax #</b>", estilo_bold),
             Paragraph(DATOS_COMPRADOR['fax'], estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph('', estilo_normal),
             Paragraph("<b>Email</b>", estilo_bold),
             Paragraph(DATOS_COMPRADOR['email'], estilo_normal)],
        ]

        tabla_cabecera = Table(datos_cliente, colWidths=[22*mm, 80*mm, 30*mm, 65*mm])
        tabla_cabecera.setStyle(TableStyle([
            ('VALIGN',       (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING',   (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 2),
            ('LINEBELOW',    (0, 0), (-1, 0), 0.5, colors.HexColor('#1a1a6e')),
        ]))
        elementos.append(tabla_cabecera)
        elementos.append(Spacer(1, 3*mm))

        # ── VENDOR / SHIP TO ──
        nombre_prov  = str(proveedor.get('nombre', ''))
        dom_prov     = str(proveedor.get('domicilio', '') or '')
        pais_nombre  = str(proveedor.get('pais_nombre', '') or '')
        telefono_prov= str(proveedor.get('telefono', '') or '')

        # Construir líneas del vendor
        vendor_lineas = [nombre_prov]
        if dom_prov and dom_prov not in ('nan', 'None', ''):
            vendor_lineas.append(dom_prov)
        if pais_nombre and pais_nombre not in ('nan', 'None', ''):
            vendor_lineas.append(pais_nombre)
        if telefono_prov and telefono_prov not in ('nan', 'None', ''):
            vendor_lineas.append(f"Tel: {telefono_prov}")

        # Rellenar hasta 4 filas para alinear con SHIP TO
        while len(vendor_lineas) < 4:
            vendor_lineas.append('')

        datos_vendor = [
            [Paragraph("<b>VENDOR</b>", estilo_bold),
             Paragraph(vendor_lineas[0], estilo_bold),
             Paragraph("<b>SHIP TO</b>", estilo_bold),
             Paragraph(DATOS_LILIS['nombre'], estilo_bold)],

            [Paragraph('', estilo_normal),
             Paragraph(vendor_lineas[1], estilo_normal),
             Paragraph('', estilo_normal),
             Paragraph(DATOS_LILIS['direccion'], estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph(vendor_lineas[2], estilo_normal),
             Paragraph('', estilo_normal),
             Paragraph(DATOS_LILIS['ciudad'], estilo_normal)],

            [Paragraph('', estilo_normal),
             Paragraph(vendor_lineas[3], estilo_normal),
             Paragraph("<b>Ultimate Destination</b>", estilo_bold),
             Paragraph("<b>BUENOS AIRES – ARGENTINA</b>", estilo_bold)],
        ]

        tabla_vendor = Table(datos_vendor, colWidths=[22*mm, 80*mm, 35*mm, 60*mm])
        tabla_vendor.setStyle(TableStyle([
            ('VALIGN',       (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING',   (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 2),
            ('LINEABOVE',    (0, 0), (-1, 0), 0.5, colors.HexColor('#1a1a6e')),
            ('LINEBELOW',    (0, -1), (-1, -1), 0.5, colors.HexColor('#1a1a6e')),
        ]))
        elementos.append(tabla_vendor)
        elementos.append(Spacer(1, 3*mm))

        # ── TÉRMINOS ──
        datos_terminos = [
            [Paragraph(f"<b>Payment terms:</b> {payment_terms}", estilo_normal),
             Paragraph(f"<b>Terms of Sale:</b> {terms_of_sale}", estilo_normal)],
        ]
        tabla_terminos = Table(datos_terminos, colWidths=[97*mm, 100*mm])
        tabla_terminos.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        elementos.append(tabla_terminos)
        elementos.append(Spacer(1, 4*mm))

        # ── TABLA DE PRODUCTOS ──
        color_header = colors.HexColor('#1a1a6e')

        encabezado = [
            Paragraph("<font color='white'><b>SKU</b></font>",    estilo_bold),
            Paragraph("<font color='white'><b>DESCRIPTION</b></font>", estilo_bold),
            Paragraph("<font color='white'><b>QTY</b></font>",    estilo_bold),
            Paragraph("<font color='white'><b>UNIT</b></font>",   estilo_bold),
            Paragraph("<font color='white'><b>U. PRICE</b></font>", estilo_bold),
            Paragraph(f"<font color='white'><b>TOTAL {moneda}</b></font>", estilo_bold),
        ]

        filas = [encabezado]
        for item in items:
            subtotal = float(item['cantidad']) * float(item['precio_unitario'])
            # Descripción: nombre del proveedor si existe, sino descripción Lilis
            desc_pdf = item.get('descripcion_proveedor') or item.get('descripcion_articulo', '')
            if str(desc_pdf).strip() in ('', 'nan', 'None'):
                desc_pdf = item.get('descripcion_articulo', '')

            filas.append([
                Paragraph(str(item.get('sku', '—')), estilo_normal),
                Paragraph(str(desc_pdf), estilo_normal),
                Paragraph(str(int(item['cantidad'])), estilo_normal),
                Paragraph(str(item.get('unidad', 'Unid.')), estilo_normal),
                Paragraph(formatear_precio(item['precio_unitario']), estilo_normal),
                Paragraph(formatear_precio(subtotal), estilo_normal),
            ])

        tabla_productos = Table(
            filas,
            colWidths=[25*mm, 85*mm, 15*mm, 15*mm, 22*mm, 25*mm],
            repeatRows=1,
        )
        tabla_productos.setStyle(TableStyle([
            # Header
            ('BACKGROUND',   (0, 0), (-1, 0), color_header),
            ('TEXTCOLOR',    (0, 0), (-1, 0), colors.white),
            ('FONTNAME',     (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE',     (0, 0), (-1, 0), 8),
            ('ALIGN',        (0, 0), (-1, 0), 'CENTER'),
            # Datos
            ('FONTNAME',     (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE',     (0, 1), (-1, -1), 8),
            ('ALIGN',        (4, 1), (-1, -1), 'RIGHT'),   # precios alineados derecha
            ('ALIGN',        (2, 1), (3, -1), 'CENTER'),   # qty y unit centrados
            # Grilla
            ('GRID',         (0, 0), (-1, -1), 0.3, colors.HexColor('#cccccc')),
            ('LINEBELOW',    (0, 0), (-1, 0), 1, color_header),
            # Padding
            ('TOPPADDING',   (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 3),
            # Filas alternadas
            *[('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f0f4ff'))
              for i in range(2, len(filas), 2)],
        ]))
        elementos.append(tabla_productos)
        elementos.append(Spacer(1, 3*mm))

        # ── TOTAL ──
        datos_total = [
            ['', '', '', '', Paragraph("<b>TOTAL U$S</b>", estilo_bold),
             Paragraph(f"<b>{formatear_precio(total)}</b>", estilo_bold)],
        ]
        tabla_total = Table(
            datos_total,
            colWidths=[25*mm, 85*mm, 15*mm, 15*mm, 22*mm, 25*mm],
        )
        tabla_total.setStyle(TableStyle([
            ('ALIGN',       (4, 0), (-1, -1), 'RIGHT'),
            ('LINEABOVE',   (4, 0), (-1, 0), 1, color_header),
            ('TOPPADDING',  (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING',(0, 0), (-1, -1), 4),
        ]))
        elementos.append(tabla_total)

        # ── PIE ──
        elementos.append(Spacer(1, 8*mm))
        fecha_pie = datetime.now().strftime('%A, %d de %B de %Y')
        elementos.append(Paragraph(
            f"{fecha_pie} &nbsp;&nbsp;&nbsp; Página 1 de 1",
            ParagraphStyle('Pie', parent=styles['Normal'],
                           fontSize=7, textColor=colors.grey, alignment=TA_CENTER)
        ))

        # Construir PDF
        doc.build(elementos)

        return archivo_pdf
