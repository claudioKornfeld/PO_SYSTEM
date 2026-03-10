#!/usr/bin/env python3
"""
Módulo Generador de Reportes
Responsable de generar reportes Excel de Altas, Cambios y Proveedores

CORRECCIÓN v2.2:
    - Reporte de ALTAS incluye todos los campos disponibles (id_ProductoProveedor,
      código, descripción, id_proveedor, num_proveedor) para que el operador
      pueda completar manualmente los campos faltantes (ANMAT, etc.).
    - Si no hay altas, el archivo Excel queda vacío (solo encabezados).
      Esto garantiza que en una segunda ejecución sin cambios el archivo
      esté vacío, indicando que no hay nada pendiente.
    - Agrega hoja "INSTRUCCIONES" con el mensaje de acción requerida.
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
from config.constantes import (
    PREFIJOS_REPORTES,
    COLUMNAS_REPORTE_ALTAS,
    COLUMNAS_REPORTE_CAMBIOS,
    COLUMNAS_PROVXART,
    COLUMNAS_PROVEEDORES,
)


class GeneradorReportes:
    """Genera reportes Excel con los resultados del procesamiento"""

    def __init__(self, rutas, logger):
        self.rutas  = rutas
        self.logger = logger
        self.archivos_generados = []

    # ------------------------------------------------------------------ #
    # REPORTE DE ALTAS
    # ------------------------------------------------------------------ #

    def generar_reporte_altas(self, df_altas):
        """
        Genera reporte Excel de ALTAS.

        El archivo se llama siempre igual (sin timestamp) para que cada
        ejecución reemplace al anterior.

        Si no hay altas, genera el archivo con encabezados pero sin datos.
        Esto permite que el operador vea "vacío" en una segunda ejecución,
        confirmando que no hay pendientes.

        Si hay altas, agrega una hoja "ACCION_REQUERIDA" con instrucciones.

        Args:
            df_altas: DataFrame con las altas detectadas (puede ser None o vacío)

        Returns:
            Path: Ruta del archivo generado
        """
        nombre_archivo = f"{PREFIJOS_REPORTES['altas'].rstrip('_')}.xlsx"
        archivo_salida = self.rutas.reportes_altas / nombre_archivo

        hay_altas = df_altas is not None and len(df_altas) > 0

        if not hay_altas:
            self.logger.info("  ℹ No hay altas — generando archivo vacío (sin pendientes)")
            # Generar Excel vacío con solo encabezados
            df_vacio = pd.DataFrame(columns=[
                'ID Producto-Proveedor',
                'Código Artículo',
                'Descripción',
                'ID Proveedor',
                'Nro. Proveedor (1-5)',
            ])
            try:
                df_vacio.to_excel(archivo_salida, index=False, sheet_name='ALTAS')
                self.logger.info(f"  ✓ Archivo vacío guardado: {archivo_salida.name}")
                self.archivos_generados.append(archivo_salida)
            except Exception as e:
                self.logger.warning(f"  ⚠ No se pudo guardar archivo vacío de altas: {e}")
            return archivo_salida

        self.logger.info(f"Generando reporte de ALTAS ({len(df_altas)} registros)...")

        # ── Construir el reporte con todos los campos disponibles ─────────
        columnas_disponibles = list(df_altas.columns)

        # Columnas que queremos mostrar (en orden), tomando las que existan
        reporte = pd.DataFrame()

        reporte['ID Producto-Proveedor'] = df_altas.get(
            'id_ProductoProveedor', pd.Series([''] * len(df_altas))
        )
        reporte['Código Artículo'] = df_altas.get(
            'Código_limpio', df_altas.get('Código', pd.Series([''] * len(df_altas)))
        )
        reporte['Descripción'] = df_altas.get(
            'Descripción', pd.Series([''] * len(df_altas))
        )
        reporte['ID Proveedor'] = df_altas.get(
            'id_proveedor', pd.Series([''] * len(df_altas))
        )
        reporte['Nro. Proveedor (1-5)'] = df_altas.get(
            'num_proveedor', pd.Series([''] * len(df_altas))
        )

        # Columnas adicionales a completar manualmente (dejar en blanco)
        reporte['Último Precio']     = ''
        reporte['Moneda']            = 'USD'
        reporte['ANMAT / Registro']  = ''
        reporte['Observaciones']     = ''

        # ── Escribir Excel con dos hojas ──────────────────────────────────
        try:
            with pd.ExcelWriter(archivo_salida, engine='openpyxl') as writer:

                # Hoja 1: datos de altas
                reporte.to_excel(writer, index=False, sheet_name='ALTAS')

                # Hoja 2: instrucciones para el operador
                instrucciones = pd.DataFrame({
                    'ACCIÓN REQUERIDA': [
                        f'⚠  Hay {len(df_altas)} alta(s) para revisar y completar.',
                        '',
                        'Por favor:',
                        '  1. Revisar cada fila en la hoja ALTAS',
                        '  2. Completar los campos en blanco (Último Precio, ANMAT, etc.)',
                        '  3. La tabla tbl_ProductoProveedor en Access ya fue actualizada',
                        '     con los datos disponibles de Gecom.',
                        '  4. Los campos en blanco deben completarse manualmente en Access.',
                        '',
                        f'Generado: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
                    ]
                })
                instrucciones.to_excel(writer, index=False, sheet_name='ACCION_REQUERIDA')

            self.logger.info(f"  ✓ Reporte guardado: {archivo_salida.name}")
            self.logger.info(f"  ⚠  HAY ALTAS PARA REVISAR Y COMPLETAR — ver {archivo_salida.name}")
            self.archivos_generados.append(archivo_salida)
            return archivo_salida

        except Exception as e:
            self.logger.error(f"  ❌ Error al generar reporte de altas: {e}")
            raise

    # ------------------------------------------------------------------ #
    # REPORTE DE CAMBIOS DE NOMBRE
    # ------------------------------------------------------------------ #

    def generar_reporte_cambios(self, df_cambios):
        """
        Genera reporte Excel de CAMBIOS DE NOMBRE.
        Sin timestamp — reemplaza el archivo anterior en cada ejecución.

        Args:
            df_cambios: DataFrame con los cambios detectados

        Returns:
            Path: Ruta del archivo generado
        """
        nombre_archivo = f"{PREFIJOS_REPORTES['cambios'].rstrip('_')}.xlsx"
        archivo_salida = self.rutas.reportes_cambios / nombre_archivo

        if df_cambios is None or len(df_cambios) == 0:
            self.logger.info("  ℹ No hay cambios de nombre para reportar")
            return None

        self.logger.info(f"Generando reporte de CAMBIOS DE NOMBRE ({len(df_cambios)} registros)...")

        from config.constantes import CAMPOS_MAESTRO

        reporte = df_cambios[[
            'id_ProductoProveedor',
            'Código',
            CAMPOS_MAESTRO['descripcion'],
            COLUMNAS_PROVXART['descripcion'],
        ]].copy()

        reporte.columns = COLUMNAS_REPORTE_CAMBIOS

        try:
            reporte.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Reporte guardado: {archivo_salida.name}")
            self.archivos_generados.append(archivo_salida)
            return archivo_salida

        except Exception as e:
            self.logger.error(f"  ❌ Error al generar reporte de cambios: {e}")
            raise

    # ------------------------------------------------------------------ #
    # LISTA DE PROVEEDORES
    # ------------------------------------------------------------------ #

    def generar_lista_proveedores(self, df_proveedores):
        """
        Genera lista Excel de proveedores internacionales activos.

        Args:
            df_proveedores: DataFrame con proveedores

        Returns:
            Path: Ruta del archivo generado
        """
        if df_proveedores is None or len(df_proveedores) == 0:
            self.logger.info("  ℹ No hay proveedores para listar")
            return None

        self.logger.info(f"Generando lista de PROVEEDORES ({len(df_proveedores)} registros)...")

        try:
            reporte = df_proveedores[[
                COLUMNAS_PROVEEDORES['codigo'],
                COLUMNAS_PROVEEDORES['nombre'],
                COLUMNAS_PROVEEDORES['domicilio'],
                COLUMNAS_PROVEEDORES['telefonos'],
                COLUMNAS_PROVEEDORES['email'],
            ]].copy()
        except KeyError as e:
            # Si alguna columna no existe, usar todas las columnas disponibles
            self.logger.warning(f"  ⚠ Columna no encontrada: {e} — usando todas las columnas")
            reporte = df_proveedores.copy()

        timestamp     = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_archivo = f"{PREFIJOS_REPORTES['proveedores']}{timestamp}.xlsx"
        archivo_salida = self.rutas.reportes / nombre_archivo

        try:
            reporte.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Lista guardada: {archivo_salida.name}")
            self.archivos_generados.append(archivo_salida)
            return archivo_salida

        except Exception as e:
            self.logger.error(f"  ❌ Error al generar lista de proveedores: {e}")
            raise

    # ------------------------------------------------------------------ #
    # GENERAR TODOS
    # ------------------------------------------------------------------ #

    def generar_todos(self, resultados, df_proveedores):
        """
        Genera todos los reportes.

        El reporte de altas SIEMPRE se genera (vacío si no hay altas),
        para que el operador pueda comprobar el estado en cualquier momento.

        Args:
            resultados:     Diccionario con 'altas', 'cambios_nombre', 'bajas'
            df_proveedores: DataFrame con proveedores internacionales

        Returns:
            list: Lista de archivos generados
        """
        self.logger.info("=" * 80)
        self.logger.info("GENERANDO REPORTES DE CONTROL")
        self.logger.info("=" * 80)
        self.logger.info("")

        # Altas: siempre generar (vacío si no hay)
        self.generar_reporte_altas(resultados.get('altas'))
        self.logger.info("")

        # Cambios: solo si hay
        if resultados.get('cambios_nombre') is not None and len(resultados['cambios_nombre']) > 0:
            self.generar_reporte_cambios(resultados['cambios_nombre'])
            self.logger.info("")

        # Bajas: solo si hay
        if resultados.get('bajas') is not None and len(resultados['bajas']) > 0:
            self.logger.info("")

        # Lista de proveedores
        if df_proveedores is not None:
            self.generar_lista_proveedores(df_proveedores)
            self.logger.info("")

        return self.archivos_generados

    def get_archivos_generados(self):
        return self.archivos_generados
