#!/usr/bin/env python3
"""
Paquete de Configuración del Sistema PO
Exporta rutas y constantes para uso en todo el sistema
"""

from .rutas import get_rutas, GestorRutas
from .constantes import (
    # Sistema
    SISTEMA, VERSION, AUTOR, EMPRESA,
    
    # Archivos
    ARCHIVOS_ENTRADA, ARCHIVOS_SALIDA,
    
    # CSV
    CSV_ENCODING, CSV_DELIMITER,
    
    # Columnas
    COLUMNAS_PROVXART, COLUMNAS_EXIST, COLUMNAS_PROVEEDORES, COLUMNAS_MAESTRO,
    CAMPOS_MAESTRO, CAMPOS_PROVXART, CAMPOS_EXIST, CAMPOS_PROVEEDORES,
    
    # Constantes
    LONGITUD_CODIGO, FORMATO_PRECIO_EUROPEO,
    
    # Mensajes
    MENSAJES,
)

__all__ = [
    'get_rutas',
    'GestorRutas',
    'SISTEMA',
    'VERSION',
    'AUTOR',
    'EMPRESA',
    'ARCHIVOS_ENTRADA',
    'ARCHIVOS_SALIDA',
    'CSV_ENCODING',
    'CSV_DELIMITER',
    'COLUMNAS_PROVXART',
    'COLUMNAS_EXIST',
    'COLUMNAS_PROVEEDORES',
    'COLUMNAS_MAESTRO',
    'CAMPOS_MAESTRO',
    'CAMPOS_PROVXART',
    'CAMPOS_EXIST',
    'CAMPOS_PROVEEDORES',
    'LONGITUD_CODIGO',
    'FORMATO_PRECIO_EUROPEO',
    'MENSAJES',
]
