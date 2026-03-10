"""
Sistema de logging para Purchase Orders
Compatible con Windows - maneja caracteres Unicode correctamente
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

def get_logger(nombre, rutas=None, guardar_archivo=True):
    """
    Crea y configura un logger
    
    Args:
        nombre: Nombre del logger
        rutas: Diccionario con rutas del sistema (opcional)
        guardar_archivo: Si debe guardar logs en archivo
        
    Returns:
        Logger configurado
    """
    logger = logging.getLogger(nombre)
    
    # Si ya tiene handlers, no agregar más
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.INFO)
    
    # Formato del log
    formato = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para consola - IMPORTANTE: usar UTF-8 en Windows
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formato)
    
    # CRÍTICO: Configurar encoding UTF-8 para la consola en Windows
    if sys.platform == 'win32':
        # Reconfigurar stdout para usar UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
    
    logger.addHandler(console_handler)
    
    # Handler para archivo (si se solicita y hay rutas)
    if guardar_archivo and rutas:
        try:
            # Crear directorio de logs si no existe
            log_dir = Path(rutas.get('logs', 'logs'))
            log_dir.mkdir(parents=True, exist_ok=True)
            
            # Nombre del archivo con timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            log_file = log_dir / f'proceso_{timestamp}.log'
            
            # Handler de archivo con encoding UTF-8
            file_handler = logging.FileHandler(
                log_file, 
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formato)
            logger.addHandler(file_handler)
            
        except Exception as e:
            logger.warning(f"No se pudo crear archivo de log: {e}")
    
    return logger


def limpiar_mensaje(mensaje):
    """
    Limpia un mensaje removiendo caracteres Unicode problemáticos para Windows
    
    Args:
        mensaje: Mensaje original
        
    Returns:
        Mensaje limpio compatible con cp1252
    """
    # Mapeo de caracteres Unicode a ASCII seguro para Windows
    reemplazos = {
        '✓': '[OK]',
        '❌': '[X]',
        '⚠': '[!]',
        'ℹ': '[i]',
        '►': '>',
        '●': '*',
        '○': 'o',
        '■': '#',
        '□': '-',
        '▪': '-',
        '▫': '-'
    }
    
    for unicode_char, ascii_char in reemplazos.items():
        mensaje = mensaje.replace(unicode_char, ascii_char)
    
    return mensaje


def log_auditoria(accion_o_logger, detalles_o_accion=None, detalles=None):
    """
    Registra una acción de auditoría
    
    Acepta dos formatos de llamada:
    1. log_auditoria(logger, accion, detalles)  # Formato explícito
    2. log_auditoria(accion, detalles)          # Formato simplificado (usa logger por defecto)
    
    Args:
        accion_o_logger: Logger a usar o descripción de la acción
        detalles_o_accion: Detalles adicionales o acción (dependiendo del formato)
        detalles: Detalles adicionales (solo en formato explícito)
    """
    import logging
    
    # Detectar qué formato se está usando
    if hasattr(accion_o_logger, 'info'):
        # Formato 1: log_auditoria(logger, accion, detalles)
        logger = accion_o_logger
        accion = detalles_o_accion
        detalles_final = detalles
    else:
        # Formato 2: log_auditoria(accion, detalles)
        logger = logging.getLogger('Auditoria')
        accion = accion_o_logger
        detalles_final = detalles_o_accion
    
    mensaje = f"[AUDITORÍA] {accion}"
    if detalles_final:
        # Si es un diccionario, convertir a string legible
        if isinstance(detalles_final, dict):
            import json
            mensaje += f" - {json.dumps(detalles_final, indent=2, default=str)}"
        else:
            mensaje += f" - {detalles_final}"
    
    logger.info(mensaje)
