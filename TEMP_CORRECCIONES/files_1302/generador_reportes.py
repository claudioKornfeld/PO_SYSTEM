#!/usr/bin/env python3
"""
Módulo Generador de Reportes
Responsable de generar reportes Excel de Altas, Cambios y Proveedores
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
from config.constantes import (
    PREFIJOS_REPORTES,
    COLUMNAS_REPORTE_ALTAS,
    COLUMNAS_REPORTE_CAMBIOS,
    COLUMNAS_PROVXART,
    COLUMNAS_PROVEEDORES
)


class GeneradorReportes:
    """Genera reportes Excel con los resultados del procesamiento"""
    
    def __init__(self, rutas, logger):
        """
        Inicializa el generador de reportes
        
        Args:
            rutas: Instancia de GestorRutas
            logger: Logger del sistema
        """
        self.rutas = rutas
        self.logger = logger
        
        # Archivos generados
        self.archivos_generados = []
    
    def generar_reporte_altas(self, df_altas):
        """
        Genera reporte Excel de ALTAS (sin timestamp, reemplaza archivo anterior)
        
        Args:
            df_altas: DataFrame con las altas detectadas
        
        Returns:
            Path: Ruta del archivo generado
        """
        if df_altas is None or len(df_altas) == 0:
            self.logger.info("  ℹ No hay altas para reportar")
            return None
        
        self.logger.info(f"Generando reporte de ALTAS...")
        
        # Preparar datos del reporte con las 4 columnas correctas
        reporte = df_altas[[
            'id_ProductoProveedor',
            'Código_limpio',
            'Descripción',
            'id_proveedor'
        ]].copy()
        
        # Renombrar columnas según COLUMNAS_REPORTE_ALTAS
        reporte.columns = COLUMNAS_REPORTE_ALTAS
        
        # Nombre de archivo SIN timestamp (reemplaza el anterior)
        nombre_archivo = f"{PREFIJOS_REPORTES['altas'].rstrip('_')}.xlsx"
        
        # Guardar en subcarpeta de reportes/altas
        archivo_salida = self.rutas.reportes_altas / nombre_archivo
        
        try:
            reporte.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Reporte guardado: {archivo_salida.name}")
            
            self.archivos_generados.append(archivo_salida)
            return archivo_salida
        
        except Exception as e:
            self.logger.error(f"  ❌ Error al generar reporte de altas: {e}")
            raise
    
    def generar_reporte_cambios(self, df_cambios):
        """
        Genera reporte Excel de CAMBIOS DE NOMBRE (sin timestamp, reemplaza archivo anterior)
        
        Args:
            df_cambios: DataFrame con los cambios detectados
        
        Returns:
            Path: Ruta del archivo generado
        """
        if df_cambios is None or len(df_cambios) == 0:
            self.logger.info("  ℹ No hay cambios de nombre para reportar")
            return None
        
        self.logger.info(f"Generando reporte de CAMBIOS DE NOMBRE...")
        
        from config.constantes import CAMPOS_MAESTRO
        
        # Preparar datos del reporte
        reporte = df_cambios[[
            'id_ProductoProveedor',
            'Código',
            CAMPOS_MAESTRO['descripcion'],
            COLUMNAS_PROVXART['descripcion']
        ]].copy()
        
        # Renombrar columnas
        reporte.columns = COLUMNAS_REPORTE_CAMBIOS
        
        # Nombre de archivo SIN timestamp (reemplaza el anterior)
        nombre_archivo = f"{PREFIJOS_REPORTES['cambios'].rstrip('_')}.xlsx"
        
        # Guardar en subcarpeta de reportes/cambios
        archivo_salida = self.rutas.reportes_cambios / nombre_archivo
        
        try:
            reporte.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Reporte guardado: {archivo_salida.name}")
            
            self.archivos_generados.append(archivo_salida)
            return archivo_salida
        
        except Exception as e:
            self.logger.error(f"  ❌ Error al generar reporte de cambios: {e}")
            raise
    
    def generar_reporte_bajas(self, df_bajas):
        """
        Genera reporte Excel de BAJAS
        
        Args:
            df_bajas: DataFrame con las bajas detectadas
        
        Returns:
            Path: Ruta del archivo generado
        """
        if df_bajas is None or len(df_bajas) == 0:
            self.logger.info("  ℹ No hay bajas para reportar")
            return None
        
        self.logger.info(f"Generando reporte de BAJAS...")
        
        from config.constantes import CAMPOS_MAESTRO
        
        # Preparar datos del reporte
        reporte = df_bajas[[
            CAMPOS_MAESTRO['id'],
            CAMPOS_MAESTRO['codigo'],
            CAMPOS_MAESTRO['descripcion'],
            CAMPOS_MAESTRO['proveedor']
        ]].copy()
        
        # Generar nombre de archivo con timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_archivo = f"{PREFIJOS_REPORTES['bajas']}{timestamp}.xlsx"
        
        # Guardar en subcarpeta de reportes/bajas
        archivo_salida = self.rutas.reportes_bajas / nombre_archivo
        
        try:
            reporte.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Reporte guardado: {archivo_salida.name}")
            
            self.archivos_generados.append(archivo_salida)
            return archivo_salida
        
        except Exception as e:
            self.logger.error(f"  ❌ Error al generar reporte de bajas: {e}")
            raise
    
    def generar_lista_proveedores(self, df_proveedores):
        """
        Genera lista Excel de PROVEEDORES activos
        
        Args:
            df_proveedores: DataFrame con proveedores
        
        Returns:
            Path: Ruta del archivo generado
        """
        if df_proveedores is None or len(df_proveedores) == 0:
            self.logger.info("  ℹ No hay proveedores para listar")
            return None
        
        self.logger.info(f"Generando lista de PROVEEDORES...")
        
        # Seleccionar columnas relevantes
        reporte = df_proveedores[[
            COLUMNAS_PROVEEDORES['codigo'],
            COLUMNAS_PROVEEDORES['nombre'],
            COLUMNAS_PROVEEDORES['domicilio'],
            COLUMNAS_PROVEEDORES['telefonos'],
            COLUMNAS_PROVEEDORES['email']
        ]].copy()
        
        # Generar nombre de archivo con timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_archivo = f"{PREFIJOS_REPORTES['proveedores']}{timestamp}.xlsx"
        
        # Guardar en carpeta de reportes
        archivo_salida = self.rutas.reportes / nombre_archivo
        
        try:
            reporte.to_excel(archivo_salida, index=False)
            self.logger.info(f"  ✓ Lista guardada: {archivo_salida.name}")
            self.logger.info(f"  ✓ {len(df_proveedores)} proveedores en sistema")
            
            self.archivos_generados.append(archivo_salida)
            return archivo_salida
        
        except Exception as e:
            self.logger.error(f"  ❌ Error al generar lista de proveedores: {e}")
            raise
    
    def generar_todos(self, resultados, df_proveedores):
        """
        Genera todos los reportes
        
        Args:
            resultados: Diccionario con resultados de detección (altas, cambios, bajas)
            df_proveedores: DataFrame con proveedores
        
        Returns:
            list: Lista de archivos generados
        """
        self.logger.info("=" * 80)
        self.logger.info("GENERANDO REPORTES")
        self.logger.info("=" * 80)
        self.logger.info("")
        
        # Generar cada reporte si hay datos
        if resultados.get('altas') is not None and len(resultados['altas']) > 0:
            self.generar_reporte_altas(resultados['altas'])
            self.logger.info("")
        
        if resultados.get('cambios_nombre') is not None and len(resultados['cambios_nombre']) > 0:
            self.generar_reporte_cambios(resultados['cambios_nombre'])
            self.logger.info("")
        
        if resultados.get('bajas') is not None and len(resultados['bajas']) > 0:
            self.generar_reporte_bajas(resultados['bajas'])
            self.logger.info("")
        
        # Siempre generar lista de proveedores
        if df_proveedores is not None:
            self.generar_lista_proveedores(df_proveedores)
            self.logger.info("")
        
        return self.archivos_generados
    
    def get_archivos_generados(self):
        """
        Retorna la lista de archivos generados
        
        Returns:
            list: Lista de rutas de archivos generados
        """
        return self.archivos_generados


if __name__ == "__main__":
    # Test del módulo
    from config.rutas import get_rutas
    from utils.logger import get_logger
    from core.cargador_datos import CargadorDatos
    from core.procesador_maestro import ProcesadorMaestro
    from core.detector_cambios import DetectorCambios
    
    rutas = get_rutas()
    logger = get_logger('TestGenerador')
    
    # Cargar datos
    cargador = CargadorDatos(rutas, logger)
    datos = cargador.cargar_todos()
    
    # Cargar y procesar maestro
    procesador = ProcesadorMaestro(rutas, logger)
    procesador.cargar_maestro()
    
    # Detectar cambios
    detector = DetectorCambios(
        procesador.get_maestro(),
        datos['provxart'],
        logger
    )
    resultados = detector.detectar_todos()
    
    # Generar reportes
    generador = GeneradorReportes(rutas, logger)
    
    try:
        archivos = generador.generar_todos(resultados, datos['proveedores'])
        
        print("\n✅ Reportes generados exitosamente")
        print(f"\nTotal de archivos: {len(archivos)}")
        for archivo in archivos:
            print(f"  - {archivo.name}")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
