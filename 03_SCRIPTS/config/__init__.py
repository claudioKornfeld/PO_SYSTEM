"""
Módulo de configuración del sistema
Expone las rutas, constantes y mensajes del sistema
"""

from .rutas import get_rutas
from .constantes import (
    # Sistema
    SISTEMA,
    VERSION,
    
    # Columnas
    COLS_PROVXART,
    COLS_EXIST,
    COLS_PRECIOS,
    COLS_EXPORTACION,
    COLS_MAESTRO,
    ORDEN_COLS_MAESTRO,
    
    # Parámetros
    PARAMS_CSV,
    PARAMS_EXCEL,
    
    # Mensajes
    MENSAJES,
    TIPOS_CAMBIO,
    ESTADOS
)

__all__ = [
    'get_rutas',
    'SISTEMA',
    'VERSION',
    'COLS_PROVXART',
    'COLS_EXIST',
    'COLS_PRECIOS',
    'COLS_EXPORTACION',
    'COLS_MAESTRO',
    'ORDEN_COLS_MAESTRO',
    'PARAMS_CSV',
    'PARAMS_EXCEL',
    'MENSAJES',
    'TIPOS_CAMBIO',
    'ESTADOS'
]
