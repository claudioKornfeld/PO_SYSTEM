#!/usr/bin/env python3
"""
Paquete utils - Utilidades del sistema
"""

from .logger import get_logger, log_auditoria
from .limpieza_datos import (
    limpiar_codigo,
    limpiar_nombre,
    limpiar_precio,
    limpiar_existencia,
    crear_id_producto_proveedor,
    validar_precio,
    normalizar_texto,
    convertir_a_numero,
)

__all__ = [
    # Logging
    'get_logger',
    'log_auditoria',
    
    # Limpieza de datos
    'limpiar_codigo',
    'limpiar_nombre',
    'limpiar_precio',
    'limpiar_existencia',
    'crear_id_producto_proveedor',
    'validar_precio',
    'normalizar_texto',
    'convertir_a_numero',
]
