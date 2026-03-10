#!/usr/bin/env python3
"""
Paquete de Utilidades del Sistema PO
Exporta funciones de limpieza de datos y logging
"""

from .limpieza_datos import (
    limpiar_codigo,
    limpiar_precio,
    limpiar_existencia,
    crear_id_producto_proveedor,
    normalizar_texto,
    validar_codigo,
    validar_precio,
    validar_existencia,
)

from .logger import get_logger, log_auditoria

__all__ = [
    # Funciones de limpieza
    'limpiar_codigo',
    'limpiar_precio',
    'limpiar_existencia',
    'crear_id_producto_proveedor',
    'normalizar_texto',
    
    # Funciones de validación
    'validar_codigo',
    'validar_precio',
    'validar_existencia',
    
    # Logging
    'get_logger',
    'log_auditoria',
]
