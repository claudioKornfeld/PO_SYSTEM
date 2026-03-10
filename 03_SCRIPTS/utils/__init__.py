#!/usr/bin/env python3
"""
Paquete de Utilidades del Sistema PO
Exporta funciones de limpieza de datos, logging y conector Access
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

from .access_connector import AccessConnector, inicializar_base_datos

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

    # Base de datos Access
    'AccessConnector',
    'inicializar_base_datos',
]
