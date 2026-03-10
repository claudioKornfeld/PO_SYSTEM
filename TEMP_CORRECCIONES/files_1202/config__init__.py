#!/usr/bin/env python3
"""
Paquete config - Configuración del sistema
"""

from .rutas import get_rutas, GestorRutas
from .constantes import (
    # Sistema
    SISTEMA,
    VERSION,
    AUTOR,
    EMPRESA,
    FECHA_VERSION,
    DESCRIPCION,
    ENTORNO,
    MODO_DEBUG,
    
    # Archivos
    ARCHIVOS_ENTRADA,
    ARCHIVOS_SALIDA,
    
    # CSV
    CSV_ENCODING,
    CSV_DELIMITER,
    CSV_QUOTECHAR,
    CSV_DECIMAL,
    CSV_THOUSANDS,
    
    # Columnas (ambas versiones)
    COLUMNAS_PROVXART,
    COLUMNAS_EXIST,
    COLUMNAS_PROVEEDORES,
    COLUMNAS_MAESTRO,
    CAMPOS_PROVXART,
    CAMPOS_EXIST,
    CAMPOS_PROVEEDORES,
    CAMPOS_MAESTRO,
    
    # Reglas de negocio
    TOLERANCIA_PRECIO,
    DETECTAR_BAJAS,
    CREAR_BACKUPS,
    MAX_BACKUPS,
    VALIDAR_PRECIOS,
    PRECIO_MINIMO,
    PRECIO_MAXIMO,
    
    # Reportes
    FORMATO_FECHA,
    FORMATO_FECHA_HORA,
    INCLUIR_TIMESTAMP,
    EXCEL_HEADER_COLOR,
    EXCEL_HEADER_FONT_COLOR,
    EXCEL_ALT_ROW_COLOR,
    
    # Logging
    LOG_NIVEL,
    LOG_FORMATO,
    LOG_FECHA_FORMATO,
    LOG_MAX_BYTES,
    LOG_BACKUP_COUNT,
    
    # Países
    CODIGOS_PAISES,
    
    # Estados
    ESTADO_ACTIVO,
    ESTADO_INACTIVO,
    ESTADO_PENDIENTE,
    
    # Mensajes
    MENSAJES,
    
    # Defaults
    EXISTENCIA_DEFAULT,
    PRECIO_DEFAULT,
    PROVEEDOR_DEFAULT,
    
    # Formatos
    SEPARADOR_ID,
    LINEA_SEPARADORA,
    FECHA_HOY,
    TIMESTAMP_ACTUAL,
)

__all__ = [
    # Funciones
    'get_rutas',
    'GestorRutas',
    
    # Sistema
    'SISTEMA',
    'VERSION',
    'AUTOR',
    'EMPRESA',
    'FECHA_VERSION',
    'DESCRIPCION',
    'ENTORNO',
    'MODO_DEBUG',
    
    # Archivos
    'ARCHIVOS_ENTRADA',
    'ARCHIVOS_SALIDA',
    
    # CSV
    'CSV_ENCODING',
    'CSV_DELIMITER',
    'CSV_QUOTECHAR',
    'CSV_DECIMAL',
    'CSV_THOUSANDS',
    
    # Columnas
    'COLUMNAS_PROVXART',
    'COLUMNAS_EXIST',
    'COLUMNAS_PROVEEDORES',
    'COLUMNAS_MAESTRO',
    'CAMPOS_PROVXART',
    'CAMPOS_EXIST',
    'CAMPOS_PROVEEDORES',
    'CAMPOS_MAESTRO',
    
    # Reglas
    'TOLERANCIA_PRECIO',
    'DETECTAR_BAJAS',
    'CREAR_BACKUPS',
    'MAX_BACKUPS',
    'VALIDAR_PRECIOS',
    'PRECIO_MINIMO',
    'PRECIO_MAXIMO',
    
    # Reportes
    'FORMATO_FECHA',
    'FORMATO_FECHA_HORA',
    'INCLUIR_TIMESTAMP',
    'EXCEL_HEADER_COLOR',
    'EXCEL_HEADER_FONT_COLOR',
    'EXCEL_ALT_ROW_COLOR',
    
    # Logging
    'LOG_NIVEL',
    'LOG_FORMATO',
    'LOG_FECHA_FORMATO',
    'LOG_MAX_BYTES',
    'LOG_BACKUP_COUNT',
    
    # Países
    'CODIGOS_PAISES',
    
    # Estados
    'ESTADO_ACTIVO',
    'ESTADO_INACTIVO',
    'ESTADO_PENDIENTE',
    
    # Mensajes
    'MENSAJES',
    
    # Defaults
    'EXISTENCIA_DEFAULT',
    'PRECIO_DEFAULT',
    'PROVEEDOR_DEFAULT',
    
    # Formatos
    'SEPARADOR_ID',
    'LINEA_SEPARADORA',
    'FECHA_HOY',
    'TIMESTAMP_ACTUAL',
]
